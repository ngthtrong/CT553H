"""`/v1/auth/*` (block D phase D3; UC-14, UC-15; FR-71…77; system/openapi.yaml tag `accounts`).

Registered in both modes so the access table of D4 sees every route; in the local mode each handler but
`GET /v1/auth/me` answers 404 exactly like a route that does not exist (FR-71). Password hashing is deliberately
slow, so every handler that hashes runs in the thread pool.
"""
from __future__ import annotations

from fastapi import APIRouter, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from degron_footprint.errors import DomainError

from .. import auth, passwords
from ..core import Core
from ..requests import read_json_body

router = APIRouter(tags=['accounts'])
BODY_LIMIT = 2048


def _core(request: Request) -> Core:
    return request.app.state.core


def _only(body: dict, allowed: set[str]) -> None:
    extra = sorted(set(body) - allowed)
    if extra:
        raise DomainError('INVALID_REQUEST', f'Unknown field "{extra[0]}".', 422, extra[0])
    missing = sorted(allowed - set(body))
    if missing:
        raise DomainError('INVALID_REQUEST', f'"{missing[0]}" is required.', 422, missing[0])


async def _body(request: Request, fields: set[str]) -> dict:
    body = await read_json_body(request, BODY_LIMIT)
    _only(body, fields)
    return body


@router.get('/v1/auth/me')
def get_me(request: Request):
    return auth.require_user(request).as_dict()


@router.post('/v1/auth/register', status_code=202)
async def register(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    auth.limit(request, 'auth-register', auth.client_of(request), core.settings.rate_limit_register)
    body = await _body(request, {'email', 'display_name', 'password'})
    email = auth.normalise_email(body['email'])
    name = auth.display_name(body['display_name'])
    password = passwords.check_policy(body['password'], email, name)

    def work():
        with core.factory() as s, s.begin():
            auth.register(s, core.settings, email, name, password)
    await run_in_threadpool(work)
    return JSONResponse(auth.ACCEPTED, status_code=202)


@router.post('/v1/auth/verify', status_code=204)
async def verify(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    auth.limit(request, 'auth-token', auth.client_of(request), core.settings.rate_limit_login)
    token = auth.token_value((await _body(request, {'token'}))['token'])
    with core.factory() as s, s.begin():
        auth.verify_email(s, token)
    return Response(status_code=204)


@router.post('/v1/auth/login')
async def login(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    n = core.settings.rate_limit_login
    auth.limit(request, 'auth-login', auth.client_of(request), n)
    body = await _body(request, {'email', 'password'})
    email = auth.normalise_email(body['email'])
    password = auth.plain_password(body['password'], 'password')
    auth.limit(request, 'auth-login-email', email, n)

    def work():
        with core.factory() as s:
            user, token = auth.login(s, core.settings, request, email, password)
            me = auth.Principal('accounts', user.user_id, user.email, user.display_name, user.role).as_dict()
            s.commit()
        return me, token
    me, token = await run_in_threadpool(work)
    response = JSONResponse(me)
    auth.set_cookie(response, core.settings, token)
    return response


@router.post('/v1/auth/logout', status_code=204)
def logout(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    p = auth.principal(request)
    with core.factory() as s, s.begin():
        auth.logout(s, p)
    response = Response(status_code=204)
    auth.clear_cookie(response, core.settings)
    return response


@router.post('/v1/auth/password', status_code=204)
async def change_password(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    p = auth.require_user(request)
    auth.limit(request, 'auth-login', auth.client_of(request), core.settings.rate_limit_login)
    body = await _body(request, {'current_password', 'new_password'})
    current = auth.plain_password(body['current_password'], 'current_password')
    new = auth.plain_password(body['new_password'], 'new_password')

    def work():
        with core.factory() as s, s.begin():
            auth.change_password(s, p, current, new)
    await run_in_threadpool(work)
    return Response(status_code=204)


@router.post('/v1/auth/password-reset', status_code=202)
async def request_reset(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    n = core.settings.rate_limit_register
    auth.limit(request, 'auth-reset', auth.client_of(request), n)
    email = auth.normalise_email((await _body(request, {'email'}))['email'])
    auth.limit(request, 'auth-reset-email', email, n)
    with core.factory() as s, s.begin():
        auth.request_reset(s, core.settings, email)
    return JSONResponse(auth.ACCEPTED, status_code=202)


@router.post('/v1/auth/password-reset/confirm', status_code=204)
async def confirm_reset(request: Request):
    core = _core(request)
    auth.accounts_only(core.settings)
    auth.limit(request, 'auth-token', auth.client_of(request), core.settings.rate_limit_login)
    body = await _body(request, {'token', 'new_password'})
    token = auth.token_value(body['token'])
    new = auth.plain_password(body['new_password'], 'new_password')

    def work():
        with core.factory() as s, s.begin():
            auth.confirm_reset(s, token, new)
    await run_in_threadpool(work)
    return Response(status_code=204)


@router.delete('/v1/auth/me', status_code=204)
async def delete_me(request: Request, confirm: bool = Query(False)):
    core = _core(request)
    auth.accounts_only(core.settings)
    p = auth.require_user(request)
    auth.limit(request, 'auth-login', auth.client_of(request), core.settings.rate_limit_login)
    password = auth.plain_password((await _body(request, {'password'}))['password'], 'password')

    def check():
        with core.factory() as s:
            user = s.get(auth.AppUser, p.user_id)
            if user is None or not passwords.verify_password(user.password_hash, password):
                raise DomainError('INVALID_CREDENTIALS', 'The password is not right.', 401, 'password')
            return auth.deletion_counts(auth.deletion_plan(s, p.user_id))
    counts = await run_in_threadpool(check)
    if not confirm:
        raise DomainError('CONFIRMATION_REQUIRED', 'Deleting the account cannot be undone. Repeat with confirm=true '
                          'to delete it.', 409, dependencies=counts)
    await run_in_threadpool(auth.delete_account, core, p)
    response = Response(status_code=204)
    auth.clear_cookie(response, core.settings)
    return response
