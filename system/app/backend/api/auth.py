"""Accounts and sessions for DF_AUTH_MODE=accounts (block D phase D3; FR-71…79, FR-87; db-design §10j).

With the default `local` mode none of this runs: `principal()` answers the implicit local operator and every account
route answers 404 exactly like a route that does not exist (FR-71, R-11).

Rules kept everywhere in this module:

* No password, token or e-mail address reaches a log line, an error message or the audit log (NFR-09, FR-87). The
  audit log records ids, an action and small counts.
* Answers that could tell whether an address is registered are identical either way: registration and reset requests
  are always 202, every failed sign-in is the same 401, and a sign-in with an unknown address still verifies a
  password against a dummy hash so it costs the same time (FR-72, FR-75, FR-76).
* A session is a random 32-byte token; the database keeps only its SHA-256 (FR-74).
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import Request, Response
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from db.models import AppSetting, AppUser, AuditLog, EmailToken, Project, ProjectMember, UserSession
from degron_footprint.errors import DomainError
from degron_footprint.validation import check_text

from . import mail, passwords
from .config import Settings

log = logging.getLogger('api.auth')

COOKIE = 'df_session'
LOCAL_OPERATOR = 'Local operator'
TOUCH_SECONDS = 60                     # write last_seen_at at most once a minute per session
ACCEPTED = {'status': 'accepted',
            'message': 'If this address can be used, a message with a link is on its way. Check your inbox.'}
INVALID_CREDENTIALS = DomainError('INVALID_CREDENTIALS', 'The e-mail address or password is not right, the address '
                                  'is not confirmed yet, or the account is locked for a while.', 401)


@dataclass(frozen=True)
class Principal:
    mode: str                           # 'local' | 'accounts'
    user_id: str | None
    email: str | None
    display_name: str
    role: str                           # 'local_operator' | 'researcher' | 'admin'
    session_hash: str | None = None

    def as_dict(self) -> dict:
        return {'mode': self.mode, 'user_id': self.user_id, 'email': self.email, 'display_name': self.display_name,
                'role': self.role}


LOCAL = Principal('local', None, None, LOCAL_OPERATOR, 'local_operator')


def now() -> datetime:
    return datetime.now(UTC)


def aware(dt: datetime) -> datetime:
    """SQLite returns naive datetimes for timezone-aware columns; every stored time here is UTC."""
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def accounts_only(settings: Settings) -> None:
    """In the local mode an account route answers like a route that does not exist."""
    if settings.auth_mode != 'accounts':
        raise StarletteHTTPException(404)


def audit(s: Session, action: str, actor_id: str | None = None, target_id: str | None = None,
          **detail: int | str | bool | None) -> None:
    """One audit entry. `detail` holds counts and fixed words only: never an address, a password or a token."""
    s.add(AuditLog(at=now(), actor_id=actor_id, action=action, target_id=target_id, detail=detail or None))


# --- input --------------------------------------------------------------------------------------------------------

def normalise_email(value: object, field: str = 'email') -> str:
    if not isinstance(value, str):
        raise DomainError('INVALID_REQUEST', f'"{field}" must be text.', 422, field)
    address = check_text(value.strip(), field).lower()
    local, _, domain = address.partition('@')
    if not (3 <= len(address) <= 254) or not local or not domain or '@' in domain or any(c.isspace() for c in address):
        raise DomainError('INVALID_REQUEST', f'"{field}" must be an e-mail address.', 422, field)
    return address


def display_name(value: object) -> str:
    if not isinstance(value, str):
        raise DomainError('INVALID_REQUEST', '"display_name" must be text.', 422, 'display_name')
    name = check_text(value.strip(), 'display_name')
    if not 1 <= len(name) <= 100:
        raise DomainError('INVALID_REQUEST', '"display_name" must have 1 to 100 characters.', 422, 'display_name')
    return name


def token_value(value: object, field: str = 'token') -> str:
    if not isinstance(value, str) or len(value) != 43 or not all(c.isalnum() or c in '-_' for c in value):
        raise DomainError('INVALID_TOKEN', 'This link is not valid. Ask for a new one.', 400, field)
    return value


def plain_password(value: object, field: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= passwords.MAX_LENGTH:
        raise DomainError('INVALID_REQUEST', f'"{field}" must be text of at most {passwords.MAX_LENGTH} characters.',
                          422, field)
    return value


# --- rate limits --------------------------------------------------------------------------------------------------

def client_of(request: Request) -> str:
    return (request.scope.get('state') or {}).get('client_ip') or 'unknown'


def limit(request: Request, bucket: str, key: str, n: int) -> None:
    ok, retry = request.app.state.core.limiter.check(key, bucket, n)
    if not ok:
        raise DomainError('RATE_LIMITED', f'Too many attempts. Try again in {retry} seconds.', 429)


# --- sessions -----------------------------------------------------------------------------------------------------

def principal(request: Request) -> Principal | None:
    """The caller: the local operator in the local mode; in `accounts` the account of a valid session, else None."""
    core = request.app.state.core
    settings: Settings = core.settings
    if settings.auth_mode != 'accounts':
        return LOCAL
    cached = request.scope.get('state', {}).get('principal')
    if cached is not None:
        return cached
    token = request.cookies.get(COOKIE)
    if not token or len(token) > 64:
        return None
    h = passwords.token_hash(token)
    t = now()
    with core.factory() as s, s.begin():
        row = s.execute(select(UserSession, AppUser).join(AppUser, AppUser.user_id == UserSession.user_id)
                        .where(UserSession.session_id_hash == h)).first()
        if row is None:
            return None
        sess, user = row
        expired = (aware(sess.expires_at) <= t
                   or aware(sess.last_seen_at) + timedelta(days=settings.session_sliding_days) <= t)
        if expired or user.state != 'active':
            s.delete(sess)
            return None
        if (t - aware(sess.last_seen_at)).total_seconds() >= TOUCH_SECONDS:
            sess.last_seen_at = t
            user.last_seen_at = t
            user.deletion_notice_at = None
        p = Principal('accounts', user.user_id, user.email, user.display_name, user.role, h)
    request.scope.setdefault('state', {})['principal'] = p
    return p


def require_user(request: Request) -> Principal:
    p = principal(request)
    if p is None:
        raise DomainError('AUTH_REQUIRED', 'Sign in to continue.', 401)
    return p


def require_admin(request: Request) -> Principal:
    p = require_user(request)
    if p.mode == 'accounts' and p.role != 'admin':
        raise DomainError('FORBIDDEN', 'This needs an administrator account.', 403)
    return p


def _start_session(s: Session, settings: Settings, user: AppUser, request: Request) -> str:
    token = passwords.new_token()
    t = now()
    agent = request.headers.get('user-agent')
    s.add(UserSession(session_id_hash=passwords.token_hash(token), user_id=user.user_id, created_at=t,
                      expires_at=t + timedelta(days=settings.session_absolute_days), last_seen_at=t,
                      user_agent_hash=passwords.token_hash(agent) if agent else None))
    return token


def set_cookie(response: Response, settings: Settings, token: str) -> None:
    response.set_cookie(COOKIE, token, max_age=settings.session_absolute_days * 86400, path='/', httponly=True,
                        secure=settings.session_secure, samesite='lax')


def clear_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(COOKIE, path='/', httponly=True, secure=settings.session_secure, samesite='lax')


# --- account operations -------------------------------------------------------------------------------------------

def account_cap(s: Session, settings: Settings) -> int:
    row = s.get(AppSetting, 'account_cap')
    return int(row.value) if row is not None and isinstance(row.value, int) else settings.max_accounts


def _issue(s: Session, settings: Settings, user: AppUser, purpose: str,
           claim: tuple[str, str] | None = None) -> None:
    """A fresh one-time link of `purpose`. A reset link replaces earlier unused reset links. A verify link carries
    `claim` — the password hash and display name of the registration that asked for it — and earlier verify links
    stay valid: each activates only its own registration's credentials (DEVIATIONS §38)."""
    if purpose != 'verify':
        s.execute(delete(EmailToken).where(EmailToken.user_id == user.user_id, EmailToken.purpose == purpose,
                                           EmailToken.used_at.is_(None)))
    token = passwords.new_token()
    t = now()
    life = (timedelta(hours=settings.verify_token_hours) if purpose == 'verify'
            else timedelta(minutes=settings.reset_token_minutes))
    s.add(EmailToken(token_hash=passwords.token_hash(token), purpose=purpose, user_id=user.user_id, created_at=t,
                     expires_at=t + life, password_hash=claim[0] if claim else None,
                     display_name=claim[1] if claim else None))
    if purpose == 'verify':
        mail.queue(s, user.email, 'verify', link=mail.link(settings, 'verify', token), hours=settings.verify_token_hours)
    else:
        mail.queue(s, user.email, 'reset', link=mail.link(settings, 'reset-password', token),
                   minutes=settings.reset_token_minutes)


def issue_reset_code(s: Session, settings: Settings, user: AppUser) -> tuple[str, datetime]:
    """FR-76 fallback: a one-time reset token handed to the administrator instead of e-mailed. Stored as a hash."""
    s.execute(delete(EmailToken).where(EmailToken.user_id == user.user_id, EmailToken.purpose == 'reset',
                                       EmailToken.used_at.is_(None)))
    token = passwords.new_token()
    t = now()
    expires = t + timedelta(minutes=settings.reset_token_minutes)
    s.add(EmailToken(token_hash=passwords.token_hash(token), purpose='reset', user_id=user.user_id, created_at=t,
                     expires_at=expires))
    return token, expires


def register(s: Session, settings: Settings, email: str, name: str, password: str) -> None:
    """FR-72. Same outcome for the caller whether or not the address exists; an existing account never changes.

    A still-unverified address gets a fresh verification link that carries **this** registration's password hash
    and name; following it activates those, not whatever an earlier registrant chose. Without that, someone could
    pre-register a victim's address with their own password and wait for the victim to register and confirm
    (pre-account hijacking; security review of 30 Nov 2026, DEVIATIONS §38)."""
    hashed = passwords.hash_password(password)            # always: the time spent does not depend on the address
    active = s.scalar(select(func.count()).select_from(AppUser).where(AppUser.state != 'deleting')) or 0
    if active >= account_cap(s, settings):
        raise DomainError('REGISTRATION_CLOSED', 'Registration is closed for now: this demo has reached its number '
                          'of accounts.', 403)
    existing = s.scalar(select(AppUser).where(AppUser.email == email))
    if existing is not None:
        if existing.state == 'pending':
            _issue(s, settings, existing, 'verify', (hashed, name))
        return
    user = AppUser(user_id=str(uuid.uuid4()), email=email, display_name=name, password_hash=hashed,
                   role='researcher', state='pending', created_at=now())
    try:
        with s.begin_nested():
            s.add(user)
    except IntegrityError:                                # registered concurrently: same answer, nothing changes
        return
    _issue(s, settings, user, 'verify', (hashed, name))
    audit(s, 'registered', user.user_id, user.user_id)


def _use_token(s: Session, token: str, purpose: str) -> AppUser:
    return _use(s, token, purpose)[0]


def _use(s: Session, token: str, purpose: str) -> tuple[AppUser, EmailToken]:
    t = now()
    row = s.get(EmailToken, passwords.token_hash(token), with_for_update=True)
    if row is None or row.purpose != purpose or row.used_at is not None or aware(row.expires_at) <= t:
        raise DomainError('INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 400, 'token')
    row.used_at = t
    user = s.get(AppUser, row.user_id)
    if user is None:
        raise DomainError('INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 400, 'token')
    return user, row


def verify_email(s: Session, token: str) -> None:
    user, row = _use(s, token, 'verify')
    if user.state != 'pending':
        raise DomainError('INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 400, 'token')
    if row.password_hash:                      # the credentials of the registration that asked for this link
        user.password_hash = row.password_hash
        user.display_name = row.display_name or user.display_name
    user.state = 'active'
    row.password_hash = row.display_name = None
    s.execute(delete(EmailToken).where(EmailToken.user_id == user.user_id, EmailToken.purpose == 'verify',
                                       EmailToken.used_at.is_(None)))
    audit(s, 'email_verified', user.user_id, user.user_id)


def login(s: Session, settings: Settings, request: Request, email: str, password: str) -> tuple[AppUser, str]:
    """FR-74/75. Every failure raises the same INVALID_CREDENTIALS after the same amount of hashing work.

    The caller passes a session **without** an open `begin()` block: a failure commits the failure count, the lock
    and the audit entry before raising, because a rollback would erase exactly what bounds password guessing."""
    try:
        return _login(s, settings, request, email, password)
    except DomainError:
        s.commit()
        raise


def _login(s: Session, settings: Settings, request: Request, email: str, password: str) -> tuple[AppUser, str]:
    t = now()
    user = s.scalar(select(AppUser).where(AppUser.email == email).with_for_update())
    ok = passwords.verify_password(user.password_hash if user else None, password)
    if user is None:
        audit(s, 'login_failed', None, None, reason='unknown')
        raise INVALID_CREDENTIALS
    if user.locked_until is not None and aware(user.locked_until) > t:
        audit(s, 'login_failed', None, user.user_id, reason='locked')
        raise INVALID_CREDENTIALS
    if not ok:
        user.failed_logins += 1
        if user.failed_logins >= settings.login_lock_failures:
            user.locked_until = t + timedelta(minutes=settings.login_lock_minutes)
            user.failed_logins = 0
            audit(s, 'login_locked', None, user.user_id, minutes=settings.login_lock_minutes)
        audit(s, 'login_failed', None, user.user_id, reason='password')
        raise INVALID_CREDENTIALS
    if user.state != 'active':
        audit(s, 'login_failed', None, user.user_id, reason=user.state)
        raise INVALID_CREDENTIALS
    user.failed_logins = 0
    user.locked_until = None
    user.last_seen_at = t
    user.deletion_notice_at = None
    if passwords.needs_rehash(user.password_hash):
        user.password_hash = passwords.hash_password(password)
    token = _start_session(s, settings, user, request)
    audit(s, 'login', user.user_id, user.user_id)
    return user, token


def logout(s: Session, p: Principal | None) -> None:
    if p is None or p.session_hash is None:
        return
    s.execute(delete(UserSession).where(UserSession.session_id_hash == p.session_hash))
    audit(s, 'logout', p.user_id, p.user_id)


def change_password(s: Session, p: Principal, current: str, new: str) -> None:
    user = s.get(AppUser, p.user_id, with_for_update=True)
    if user is None or not passwords.verify_password(user.password_hash, current):
        raise DomainError('INVALID_CREDENTIALS', 'The current password is not right.', 401, 'current_password')
    passwords.check_policy(new, user.email, user.display_name, 'new_password')
    user.password_hash = passwords.hash_password(new)
    s.execute(delete(UserSession).where(UserSession.user_id == user.user_id,
                                        UserSession.session_id_hash != p.session_hash))
    audit(s, 'password_changed', user.user_id, user.user_id)


def request_reset(s: Session, settings: Settings, email: str) -> None:
    user = s.scalar(select(AppUser).where(AppUser.email == email))
    if user is not None and user.state == 'active':
        _issue(s, settings, user, 'reset')
        audit(s, 'password_reset_requested', None, user.user_id)


def confirm_reset(s: Session, token: str, new: str) -> None:
    user = _use_token(s, token, 'reset')
    if user.state != 'active':
        raise DomainError('INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 400, 'token')
    passwords.check_policy(new, user.email, user.display_name, 'new_password')
    user.password_hash = passwords.hash_password(new)
    user.failed_logins = 0
    user.locked_until = None
    s.execute(delete(UserSession).where(UserSession.user_id == user.user_id))
    audit(s, 'password_reset', user.user_id, user.user_id)


# --- account deletion (FR-77) ---------------------------------------------------------------------------------------

def _successor(s: Session, pid: str) -> str | None:
    """The longest-standing active editor of a project (D-S1 §7, D1-d), or None."""
    return s.scalar(select(ProjectMember.user_id).where(
        ProjectMember.project_id == pid, ProjectMember.role == 'editor', ProjectMember.state == 'active')
        .order_by(ProjectMember.accepted_at, ProjectMember.user_id).limit(1))


@dataclass(frozen=True)
class DeletionPlan:
    transfer: list[str]                 # owned projects that pass to their longest-standing editor
    delete: list[str]                   # owned projects with no editor: deleted with their files
    memberships: int                    # projects of others the account belongs to (pending or active)


def deletion_plan(s: Session, user_id: str | None) -> DeletionPlan:
    owned = s.scalars(select(Project.project_id).where(Project.owner_id == user_id)
                      .order_by(Project.created_at, Project.project_id)).all()
    transfer = [pid for pid in owned if _successor(s, pid) is not None]
    memberships = s.scalar(select(func.count()).select_from(ProjectMember)
                           .where(ProjectMember.user_id == user_id)) or 0
    return DeletionPlan(transfer, [pid for pid in owned if pid not in transfer], int(memberships))


def deletion_counts(plan: DeletionPlan) -> dict[str, int]:
    return {'projects_transferred': len(plan.transfer), 'projects_deleted': len(plan.delete),
            'memberships': plan.memberships}


def delete_account(core, p: Principal) -> dict[str, int]:
    """Transfer or delete every owned project, then remove the account (sessions, links, quota and memberships
    cascade). A project left without an editor is deleted with its files through the FR-33 path."""
    from .routers.projects import delete_project_now
    with core.factory() as s, s.begin():
        user = s.get(AppUser, p.user_id, with_for_update=True)
        if user is None:
            raise DomainError('AUTH_REQUIRED', 'Sign in to continue.', 401)
        user.state = 'deleting'
        plan = deletion_plan(s, user.user_id)
        for pid in plan.transfer:
            heir = _successor(s, pid)
            s.execute(delete(ProjectMember).where(ProjectMember.project_id == pid, ProjectMember.user_id == heir))
            s.execute(update(Project).where(Project.project_id == pid).values(owner_id=heir))
            audit(s, 'project_transferred', user.user_id, pid)
        s.execute(delete(UserSession).where(UserSession.user_id == user.user_id))
    for pid in plan.delete:
        delete_project_now(core, pid)
        with core.factory() as s, s.begin():
            audit(s, 'project_deleted', p.user_id, pid)
    counts = deletion_counts(plan)
    with core.factory() as s, s.begin():
        s.execute(update(ProjectMember).where(ProjectMember.invited_by == p.user_id).values(invited_by=None))
        s.execute(delete(AppUser).where(AppUser.user_id == p.user_id))
        audit(s, 'account_deleted', p.user_id, p.user_id, **counts)
    log.info('account deleted transferred=%d deleted=%d memberships=%d', counts['projects_transferred'],
             counts['projects_deleted'], counts['memberships'])
    return counts


def create_admin(s: Session, email: str, name: str, password: str) -> AppUser:
    """`python -m api.admin_cli create-admin`: an active administrator, no e-mail verification."""
    if s.scalar(select(AppUser).where(AppUser.email == email)) is not None:
        raise DomainError('INVALID_REQUEST', 'An account with this address exists already.', 409, 'email')
    passwords.check_policy(password, email, name)
    user = AppUser(user_id=str(uuid.uuid4()), email=email, display_name=name,
                   password_hash=passwords.hash_password(password), role='admin', state='active', created_at=now())
    s.add(user)
    s.flush()
    audit(s, 'admin_created', None, user.user_id)
    return user


# --- inactivity (FR-78, D-S1 Q6; block D phase D10) ------------------------------------------------------------------

def sweep_inactive(core, at: datetime | None = None) -> dict[str, int]:
    """Notice, then delete, accounts left unused (accounts mode only; run hourly by the API process).

    * an active or locked researcher idle for `inactive_days - inactive_notice_days` days gets a notice, and so do the
      members of the projects it owns (they may lose access);
    * one idle for `inactive_days` days whose notice is at least `inactive_notice_days` old is deleted by FR-77
      (owned projects pass to the longest-standing editor or are deleted with their files);
    * an address never confirmed is removed after `inactive_days` days (it holds no project);
    * administrators are never deleted by the sweep. Signing in clears the notice (`login`, `principal`).
    Idle time counts from the last sign-in or request, else from registration."""
    settings: Settings = core.settings
    t = at or now()
    idle = timedelta(days=settings.inactive_days)
    notice = timedelta(days=settings.inactive_notice_days)
    done = {'noticed': 0, 'deleted': 0, 'unconfirmed_removed': 0}
    to_delete: list[Principal] = []
    with core.factory() as s, s.begin():
        for u in s.scalars(select(AppUser).where(AppUser.role != 'admin')).all():
            last = aware(u.last_seen_at or u.created_at)
            if u.state == 'pending':
                if t - last >= idle:
                    s.delete(u)
                    audit(s, 'unconfirmed_removed', None, u.user_id)
                    done['unconfirmed_removed'] += 1
                continue
            if u.state not in ('active', 'locked'):
                continue
            if u.deletion_notice_at is None and t - last >= idle - notice:
                when = (t + notice).date().isoformat()
                origin = settings.public_origin.rstrip('/')
                mail.queue(s, u.email, 'deletion_notice', idle=(t - last).days, when=when, origin=origin)
                for pid in s.scalars(select(Project.project_id).where(Project.owner_id == u.user_id)):
                    for m in s.scalars(select(AppUser).join(ProjectMember, ProjectMember.user_id == AppUser.user_id)
                                       .where(ProjectMember.project_id == pid, ProjectMember.state == 'active')):
                        mail.queue(s, m.email, 'member_notice', when=when, origin=origin)
                u.deletion_notice_at = t
                audit(s, 'account_deletion_noticed', None, u.user_id)
                done['noticed'] += 1
            elif (u.deletion_notice_at is not None and t - last >= idle
                  and t - aware(u.deletion_notice_at) >= notice):
                to_delete.append(Principal('accounts', u.user_id, u.email, u.display_name, u.role))
    for p in to_delete:
        delete_account(core, p)
        done['deleted'] += 1
    if any(done.values()):
        log.info('inactivity sweep noticed=%d deleted=%d unconfirmed_removed=%d', done['noticed'], done['deleted'],
                 done['unconfirmed_removed'])
    return done
