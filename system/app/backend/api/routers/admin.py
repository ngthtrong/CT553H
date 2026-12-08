"""Local admin page endpoints (plan-system 4.2)."""
from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from sqlalchemy import delete, func, select

from db.models import (AnalysisJob, AppSetting, AppUser, AuditLog, EmailOutbox, ProjectMember, UserQuota,
                       UserSession)
from degron_footprint.errors import DomainError

from .. import admin, auth, quota
from .. import workspace_store as ws
from ..requests import read_json_body
from .predict import NO_STORE

router = APIRouter(tags=['operations'])
log = logging.getLogger('api.admin')


def _guard(request: Request):
    core = request.app.state.core
    admin.check_allowed(getattr(request.state, 'client_ip', None), core.settings.admin_allowed_networks)
    return core


@router.get('/v1/admin/status')
async def admin_status(request: Request):
    core = _guard(request)
    return JSONResponse(await run_in_threadpool(admin.status, core), headers=NO_STORE)


@router.post('/v1/admin/registry/reload')
async def reload_registry(request: Request):
    """Reload the registry: every weights file is hashed again; a mismatch takes the model out of service."""
    core = _guard(request)
    await run_in_threadpool(core.reload_registry)
    if core.settings.auth_mode == 'accounts':
        with core.factory() as s, s.begin():
            auth.audit(s, 'registry_reloaded', auth.require_admin(request).user_id, None)
    log.info('registry reloaded from the admin page: %d models serving', len(core.registry.models))
    return JSONResponse(await run_in_threadpool(admin.status, core), headers=NO_STORE)


# --- user administration: DF_AUTH_MODE=accounts only (block D phase D4; FR-85, FR-86, UC-16, UC-17) -------------

USER_STATES = ('active', 'locked')
USER_ROLES = ('researcher', 'admin')


def _accounts_admin(request: Request):
    core = _guard(request)
    auth.accounts_only(core.settings)
    return core, auth.require_admin(request)


def _admin_user(s, settings, u: AppUser) -> dict:
    use = quota.usage(s, settings, u.user_id)
    members = s.scalar(select(func.count()).select_from(ProjectMember).where(ProjectMember.user_id == u.user_id)) or 0
    return {'user_id': u.user_id, 'email': u.email, 'display_name': u.display_name, 'role': u.role, 'state': u.state,
            'created_at': ws.iso(u.created_at), 'last_seen_at': ws.iso(u.last_seen_at),
            'locked_until': ws.iso(u.locked_until), 'projects_owned': use['projects'], 'memberships': int(members),
            'jobs_today': use['jobs_today'], 'storage_bytes': use['storage_bytes']}


def _user(s, user_id: str, *, lock: bool = False) -> AppUser:
    u = s.get(AppUser, ws.parse_id(user_id, 'user_id'), with_for_update=lock)
    if u is None:
        raise DomainError('INVALID_REQUEST', 'No account has this id.', 404, 'user_id')
    return u


@router.get('/v1/admin/users')
def list_users(request: Request, offset: int = Query(0), limit: int = Query(50), q: str = Query('', max_length=100),
               state: str | None = Query(None), role: str | None = Query(None)):
    """Accounts, oldest first. `q` is a case-insensitive part of the name or address; `state` and `role` are exact."""
    core, _me = _accounts_admin(request)
    ws.check_page(offset, limit)
    if state is not None and state not in ('pending', 'active', 'locked', 'deleting'):
        raise DomainError('INVALID_REQUEST', 'state must be pending, active, locked or deleting.', 422, 'state')
    if role is not None and role not in USER_ROLES:
        raise DomainError('INVALID_REQUEST', 'role must be "researcher" or "admin".', 422, 'role')
    where = []
    needle = q.strip().lower()
    if needle:
        like = '%' + needle.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
        where.append(func.lower(AppUser.email).like(like, escape='\\') | func.lower(AppUser.display_name).like(like, escape='\\'))
    if state is not None:
        where.append(AppUser.state == state)
    if role is not None:
        where.append(AppUser.role == role)
    with core.factory() as s:
        total = s.scalar(select(func.count()).select_from(AppUser).where(*where)) or 0
        rows = s.scalars(select(AppUser).where(*where).order_by(AppUser.created_at, AppUser.user_id)
                         .offset(offset).limit(limit))
        return JSONResponse(ws.page([_admin_user(s, core.settings, u) for u in rows], int(total), offset, limit),
                            headers=NO_STORE)


@router.patch('/v1/admin/users/{user_id}')
async def update_user(request: Request, user_id: str):
    core, me = _accounts_admin(request)
    body = await read_json_body(request, 512)
    if not body or set(body) - {'state', 'role'}:
        raise DomainError('INVALID_REQUEST', 'Send {state} and/or {role}.', 422)
    if 'state' in body and body['state'] not in USER_STATES:
        raise DomainError('INVALID_REQUEST', 'state must be "active" or "locked".', 422, 'state')
    if 'role' in body and body['role'] not in USER_ROLES:
        raise DomainError('INVALID_REQUEST', 'role must be "researcher" or "admin".', 422, 'role')
    with core.factory() as s, s.begin():
        u = _user(s, user_id, lock=True)
        if u.user_id == me.user_id:
            raise DomainError('INVALID_REQUEST', 'An administrator cannot lock or demote themself.', 409)
        if u.state in ('pending', 'deleting'):
            raise DomainError('INVALID_REQUEST', f'This account is {u.state}; its state cannot be changed here.', 409)
        if body.get('state') == 'locked' and u.state != 'locked':
            u.state = 'locked'
            s.execute(delete(UserSession).where(UserSession.user_id == u.user_id))
            auth.audit(s, 'user_locked', me.user_id, u.user_id)
        elif body.get('state') == 'active' and u.state != 'active':
            u.state, u.locked_until, u.failed_logins = 'active', None, 0
            auth.audit(s, 'user_unlocked', me.user_id, u.user_id)
        if 'role' in body and body['role'] != u.role:
            u.role = body['role']
            auth.audit(s, 'role_changed', me.user_id, u.user_id, role=u.role)
        s.flush()
        return JSONResponse(_admin_user(s, core.settings, u), headers=NO_STORE)


@router.put('/v1/admin/users/{user_id}/quota')
async def set_quota(request: Request, user_id: str):
    core, me = _accounts_admin(request)
    body = await read_json_body(request, 512)
    if set(body) != set(quota.FIELDS):
        raise DomainError('INVALID_REQUEST', f'Send exactly {", ".join(quota.FIELDS)} (null = instance default).', 422)
    for k, v in body.items():
        if v is not None and (not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 2 ** 40):
            raise DomainError('INVALID_REQUEST', f'{k} must be a non-negative integer or null.', 422, k)
    with core.factory() as s, s.begin():
        u = _user(s, user_id)
        row = s.get(UserQuota, u.user_id) or UserQuota(user_id=u.user_id)
        for k, v in body.items():
            setattr(row, k, v)
        row.updated_at = datetime.now(UTC)
        s.add(row)
        auth.audit(s, 'quota_changed', me.user_id, u.user_id)
        s.flush()
        return JSONResponse(quota.report(s, core.settings, u.user_id), headers=NO_STORE)


@router.post('/v1/admin/users/{user_id}/reset-code', status_code=201)
def reset_code(request: Request, user_id: str):
    core, me = _accounts_admin(request)
    with core.factory() as s, s.begin():
        u = _user(s, user_id, lock=True)
        if u.state != 'active':
            raise DomainError('INVALID_REQUEST', 'Only an active account can be given a reset code.', 409)
        token, expires = auth.issue_reset_code(s, core.settings, u)
        auth.audit(s, 'reset_code_issued', me.user_id, u.user_id)
    return JSONResponse({'token': token, 'expires_at': ws.iso(expires)}, status_code=201, headers=NO_STORE)


@router.get('/v1/admin/audit')
def audit_log(request: Request, offset: int = Query(0), limit: int = Query(50), action: str | None = Query(None, max_length=64),
              days: int | None = Query(None)):
    """The audit log, newest first. `action` is exact; `days` keeps the entries of the last N days (1 to 365)."""
    core, _me = _accounts_admin(request)
    ws.check_page(offset, limit)
    if days is not None and not 1 <= days <= 365:
        raise DomainError('INVALID_REQUEST', 'days must be between 1 and 365.', 422, 'days')
    where = []
    if action:
        where.append(AuditLog.action == action)
    if days is not None:
        where.append(AuditLog.at >= datetime.now(UTC) - timedelta(days=days))
    with core.factory() as s:
        total = s.scalar(select(func.count()).select_from(AuditLog).where(*where)) or 0
        rows = s.scalars(select(AuditLog).where(*where).order_by(AuditLog.event_id.desc()).offset(offset).limit(limit))
        items = [{'event_id': e.event_id, 'at': ws.iso(e.at), 'actor_id': e.actor_id, 'action': e.action,
                  'target_id': e.target_id, 'detail': e.detail} for e in rows]
    return JSONResponse(ws.page(items, int(total), offset, limit), headers=NO_STORE)


def _settings(s, settings) -> dict:
    return {'account_cap': auth.account_cap(s, settings), 'default_quota': quota.defaults(s, settings)}


@router.get('/v1/admin/settings')
def get_settings(request: Request):
    core, _me = _accounts_admin(request)
    with core.factory() as s:
        return JSONResponse(_settings(s, core.settings), headers=NO_STORE)


@router.put('/v1/admin/settings')
async def put_settings(request: Request):
    core, me = _accounts_admin(request)
    body = await read_json_body(request, 1024)
    dq = body.get('default_quota')
    if set(body) != {'account_cap', 'default_quota'} or not isinstance(dq, dict) or set(dq) != set(quota.FIELDS):
        raise DomainError('INVALID_REQUEST', 'Send {account_cap, default_quota{...}}.', 422)
    values = {'account_cap': body['account_cap'], **dq}
    for k, v in values.items():
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 2 ** 40:
            raise DomainError('INVALID_REQUEST', f'{k} must be a non-negative integer.', 422, k)
    t = datetime.now(UTC)
    with core.factory() as s, s.begin():
        for key, value in (('account_cap', body['account_cap']), ('default_quota', dq)):
            row = s.get(AppSetting, key) or AppSetting(key=key)
            row.value, row.updated_at = value, t
            s.add(row)
        auth.audit(s, 'setting_changed', me.user_id, None)
        s.flush()
        return JSONResponse(_settings(s, core.settings), headers=NO_STORE)


# --- sessions, usage and mail: counts and states only (D3-C of plan-admin-console-2026-12-06) ----------------------

def _live_sessions(settings, t: datetime):
    """A session counts while both its absolute and its sliding limit are in the future (the rule of auth.resolve)."""
    return (UserSession.expires_at > t,
            UserSession.last_seen_at > t - timedelta(days=settings.session_sliding_days))


@router.get('/v1/admin/sessions')
def list_sessions(request: Request, offset: int = Query(0), limit: int = Query(50)):
    """Accounts that hold a live session, with how many. Never a token, a client address or a browser string."""
    core, _me = _accounts_admin(request)
    ws.check_page(offset, limit)
    t = datetime.now(UTC)
    live = _live_sessions(core.settings, t)
    with core.factory() as s:
        grouped = (select(UserSession.user_id, func.count().label('n'), func.min(UserSession.created_at).label('first'),
                          func.max(UserSession.last_seen_at).label('last'))
                   .where(*live).group_by(UserSession.user_id).subquery())
        total = s.scalar(select(func.count()).select_from(grouped)) or 0
        sessions_total = s.scalar(select(func.coalesce(func.sum(grouped.c.n), 0))) or 0
        rows = s.execute(select(AppUser, grouped.c.n, grouped.c.first, grouped.c.last)
                         .join(grouped, grouped.c.user_id == AppUser.user_id)
                         .order_by(grouped.c.last.desc(), AppUser.user_id).offset(offset).limit(limit)).all()
        items = [{'user_id': u.user_id, 'email': u.email, 'display_name': u.display_name, 'sessions': int(n),
                  'oldest_created_at': ws.iso(first), 'last_seen_at': ws.iso(last)} for u, n, first, last in rows]
    return JSONResponse({**ws.page(items, int(total), offset, limit), 'sessions_total': int(sessions_total)},
                        headers=NO_STORE)


@router.delete('/v1/admin/users/{user_id}/sessions')
def revoke_sessions(request: Request, user_id: str):
    """Sign an account out everywhere. Not one's own: the administrator would cut the very session doing it."""
    core, me = _accounts_admin(request)
    with core.factory() as s, s.begin():
        u = _user(s, user_id, lock=True)
        if u.user_id == me.user_id:
            raise DomainError('INVALID_REQUEST', 'An administrator cannot revoke their own sessions here; sign out instead.',
                              409)
        n = s.execute(delete(UserSession).where(UserSession.user_id == u.user_id)).rowcount or 0
        auth.audit(s, 'sessions_revoked', me.user_id, u.user_id, count=int(n))
    return JSONResponse({'revoked': int(n)}, headers=NO_STORE)


USAGE_EVENTS = {'registered': 'registrations', 'email_verified': 'verified', 'login': 'logins',
                'login_failed': 'failed_logins', 'login_locked': 'lockouts', 'account_deleted': 'deletions'}


@router.get('/v1/admin/usage')
def usage_stats(request: Request, days: int = Query(14)):
    """Per-day counts of account events and submitted jobs, plus the accounts by state. A count, never a name."""
    core, _me = _accounts_admin(request)
    if not 1 <= days <= 90:
        raise DomainError('INVALID_REQUEST', 'days must be between 1 and 90.', 422, 'days')
    today = datetime.now(UTC).date()
    first = today - timedelta(days=days - 1)
    start = datetime.combine(first, datetime.min.time(), tzinfo=UTC)
    series = {first + timedelta(days=i): dict.fromkeys(['jobs', *USAGE_EVENTS.values()], 0) for i in range(days)}
    with core.factory() as s:
        for at, action in s.execute(select(AuditLog.at, AuditLog.action)
                                    .where(AuditLog.at >= start, AuditLog.action.in_(list(USAGE_EVENTS)))):
            series[at.astimezone(UTC).date()][USAGE_EVENTS[action]] += 1
        for (at,) in s.execute(select(AnalysisJob.created_at).where(AnalysisJob.created_at >= start)):
            series[at.astimezone(UTC).date()]['jobs'] += 1
        states = dict(s.execute(select(AppUser.state, func.count()).group_by(AppUser.state)).all())
        admins = s.scalar(select(func.count()).select_from(AppUser).where(AppUser.role == 'admin')) or 0
        cap = auth.account_cap(s, core.settings)
    return JSONResponse({
        'days': [{'date': d.isoformat(), **v} for d, v in series.items()],
        'accounts': {'by_state': {k: int(v) for k, v in states.items()}, 'administrators': int(admins), 'cap': int(cap)},
    }, headers=NO_STORE)


MAIL_STUCK_ATTEMPTS = 5                    # the sender stops after this many tries (mail.deliver_pending)


@router.get('/v1/admin/mail')
def mail_status(request: Request):
    """The e-mail queue by number: what waits, what failed and how. Never an address, a link or a body."""
    core, _me = _accounts_admin(request)
    t = datetime.now(UTC)
    waiting = EmailOutbox.sent_at.is_(None)
    with core.factory() as s:
        def count(*where) -> int:
            return int(s.scalar(select(func.count()).select_from(EmailOutbox).where(*where)) or 0)
        oldest = s.scalar(select(func.min(EmailOutbox.created_at)).where(waiting))
        by_template = dict(s.execute(select(EmailOutbox.template, func.count()).where(waiting)
                                     .group_by(EmailOutbox.template)).all())
        errors = dict(s.execute(select(EmailOutbox.last_error, func.count())
                                .where(waiting, EmailOutbox.last_error.is_not(None))
                                .group_by(EmailOutbox.last_error)).all())
        out = {
            'backend': core.settings.mail_backend,
            'smtp_configured': bool(core.settings.smtp_host),
            'waiting': count(waiting),
            'retrying': count(waiting, EmailOutbox.attempts > 0, EmailOutbox.attempts < MAIL_STUCK_ATTEMPTS),
            'stuck': count(waiting, EmailOutbox.attempts >= MAIL_STUCK_ATTEMPTS),
            'sent_24h': count(EmailOutbox.sent_at >= t - timedelta(hours=24)),
            'oldest_waiting_seconds': None if oldest is None else max(0, int((t - oldest.astimezone(UTC)).total_seconds())),
            'waiting_by_template': {k: int(v) for k, v in by_template.items()},
            'errors': {k: int(v) for k, v in errors.items()},
        }
    return JSONResponse(out, headers=NO_STORE)
