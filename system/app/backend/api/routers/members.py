"""Project sharing, invitations and one's own quota (block D phase D4; UC-17, UC-18; FR-82, FR-86).

The access rule of each route is in `api/access.py`; these handlers add what a rule cannot express: only the owner
sees members' addresses, a member may remove only themself, the owner can neither leave nor be removed, and an
invitation answers the same whether or not the address has an account. All of it is 404 in the local mode.
"""
from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy import delete, select

from db.models import AppUser, Project, ProjectMember
from degron_footprint.errors import DomainError

from .. import access, auth, mail, quota
from .. import workspace_store as ws
from ..requests import read_json_body

router = APIRouter(tags=['accounts'])
ROLES = ('editor', 'viewer')


def _member_dict(m: ProjectMember | None, user: AppUser, role: str, show_email: bool) -> dict:
    return {'user_id': user.user_id, 'display_name': user.display_name,
            'email': user.email if show_email else None, 'role': role,
            'state': m.state if m is not None else 'active',
            'invited_at': ws.iso(m.created_at) if m is not None else None,
            'accepted_at': ws.iso(m.accepted_at) if m is not None else None}


def _grant(request: Request) -> access.Grant:
    g = access.current_grant(request)
    assert g is not None
    return g


@router.get('/v1/projects/{project_id}/members')
def list_members(request: Request, project_id: str):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    g = _grant(request)
    owner_view = g.role == 'owner'
    with core.factory() as s:
        items = []
        owner = s.get(AppUser, g.owner_id) if g.owner_id else None
        if owner is not None:
            items.append(_member_dict(None, owner, 'owner', owner_view))
        rows = s.execute(select(ProjectMember, AppUser).join(AppUser, AppUser.user_id == ProjectMember.user_id)
                         .where(ProjectMember.project_id == g.project_id)
                         .order_by(ProjectMember.accepted_at, ProjectMember.created_at, ProjectMember.user_id)).all()
        for m, u in rows:
            if m.state == 'pending' and not owner_view:
                continue                                   # an open invitation is the owner's business
            items.append(_member_dict(m, u, m.role, owner_view))
    return {'items': items, 'my_role': g.role}


@router.post('/v1/projects/{project_id}/members', status_code=202)
async def invite(request: Request, project_id: str):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    g = _grant(request)
    p = auth.require_user(request)
    auth.limit(request, 'auth-invite', auth.client_of(request), core.settings.rate_limit_login)
    body = await read_json_body(request, 1024)
    if set(body) != {'email', 'role'}:
        raise DomainError('INVALID_REQUEST', 'Send {email, role}.', 422)
    email = auth.normalise_email(body['email'])
    role = body['role']
    if role not in ROLES:
        raise DomainError('INVALID_REQUEST', 'role must be "editor" or "viewer".', 422, 'role')
    with core.factory() as s, s.begin():
        user = s.scalar(select(AppUser).where(AppUser.email == email, AppUser.state == 'active'))
        if user is not None and user.user_id != g.owner_id and s.get(ProjectMember, (g.project_id, user.user_id)) is None:
            s.add(ProjectMember(project_id=g.project_id, user_id=user.user_id, role=role, state='pending',
                                invited_by=p.user_id, created_at=datetime.now(UTC)))
            mail.queue(s, user.email, 'invitation', origin=core.settings.public_origin.rstrip('/'))
            auth.audit(s, 'member_invited', p.user_id, g.project_id, role=role)
    return JSONResponse({'status': 'accepted', 'message': 'If this address has an account, it has an invitation '
                         'to accept after signing in.'}, status_code=202)


@router.patch('/v1/projects/{project_id}/members/{user_id}')
async def change_role(request: Request, project_id: str, user_id: str):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    g = _grant(request)
    p = auth.require_user(request)
    uid = ws.parse_id(user_id, 'user_id')
    body = await read_json_body(request, 512)
    if set(body) != {'role'} or body['role'] not in ROLES:
        raise DomainError('INVALID_REQUEST', 'Send {role: "editor" | "viewer"}.', 422, 'role')
    with core.factory() as s, s.begin():
        m = s.get(ProjectMember, (g.project_id, uid), with_for_update=True)
        if m is None:
            raise DomainError('INVALID_REQUEST', 'This account is not a member of the project.', 404, 'user_id')
        m.role = body['role']
        auth.audit(s, 'member_role_changed', p.user_id, g.project_id, role=m.role)
        user = s.get(AppUser, uid)
        assert user is not None
        return _member_dict(m, user, m.role, True)


@router.delete('/v1/projects/{project_id}/members/{user_id}', status_code=204)
def remove_member(request: Request, project_id: str, user_id: str):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    g = _grant(request)
    p = auth.require_user(request)
    uid = ws.parse_id(user_id, 'user_id')
    if uid == g.owner_id:
        raise DomainError('INVALID_REQUEST', 'The owner cannot leave or be removed; delete the project or the '
                          'account instead.', 409, 'user_id')
    if g.role != 'owner' and uid != p.user_id:
        raise DomainError('FORBIDDEN', 'Only the owner removes other members.', 403)
    with core.factory() as s, s.begin():
        gone = s.execute(delete(ProjectMember).where(ProjectMember.project_id == g.project_id,
                                                     ProjectMember.user_id == uid))
        if not getattr(gone, 'rowcount', 0):
            raise DomainError('INVALID_REQUEST', 'This account is not a member of the project.', 404, 'user_id')
        auth.audit(s, 'member_left' if uid == p.user_id else 'member_removed', p.user_id, g.project_id)
    return Response(status_code=204)


@router.get('/v1/auth/invitations')
def list_invitations(request: Request):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    p = auth.require_user(request)
    with core.factory() as s:
        rows = s.execute(select(ProjectMember, Project.name).join(Project, Project.project_id == ProjectMember.project_id)
                         .where(ProjectMember.user_id == p.user_id, ProjectMember.state == 'pending',
                                Project.deletion_state == 'active')
                         .order_by(ProjectMember.created_at.desc(), ProjectMember.project_id)).all()
        out = []
        for m, name in rows:
            inviter = s.get(AppUser, m.invited_by) if m.invited_by else None
            out.append({'project_id': m.project_id, 'project_name': name, 'role': m.role,
                        'invited_by': inviter.display_name if inviter else None, 'invited_at': ws.iso(m.created_at)})
    return {'items': out}


@router.post('/v1/auth/invitations/{project_id}/{decision}', status_code=204)
def answer_invitation(request: Request, project_id: str, decision: str):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    p = auth.require_user(request)
    pid = ws.parse_id(project_id, 'project_id')
    if decision not in ('accept', 'decline'):
        raise DomainError('INVALID_REQUEST', 'decision must be "accept" or "decline".', 422, 'decision')
    with core.factory() as s, s.begin():
        m = s.get(ProjectMember, (pid, p.user_id), with_for_update=True)
        if m is None or m.state != 'pending':
            raise DomainError('PROJECT_NOT_FOUND', 'No project has this id.', 404)
        if decision == 'accept':
            m.state = 'active'
            m.accepted_at = datetime.now(UTC)
            auth.audit(s, 'member_joined', p.user_id, pid)
        else:
            s.delete(m)
            auth.audit(s, 'member_declined', p.user_id, pid)
    return Response(status_code=204)


@router.get('/v1/auth/usage')
def own_usage(request: Request):
    core = request.app.state.core
    auth.accounts_only(core.settings)
    p = auth.require_user(request)
    assert p.user_id is not None
    with core.factory() as s:
        return quota.report(s, core.settings, p.user_id)


@router.get('/v1/demo')
def demo(request: Request):
    """FR-84: the sample tiles a guest may score, in the order configured. Empty in the local mode."""
    core = request.app.state.core
    if core.settings.auth_mode != 'accounts':
        return {'tiles': []}
    out = []
    for item in core.settings.demo_tiles:
        acc, _, n = item.partition(':')
        if acc.strip() and n.strip().isdigit():
            out.append({'uniprot_id': acc.strip().upper(), 'tile_index': int(n)})
    return {'tiles': out}
