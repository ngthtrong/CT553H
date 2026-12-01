"""AUTH-01…10, AUTH-12…14 (block D phase D3; SRS FR-71…79, FR-87, FR-88; test-plan §6.3).

AUTH-11 (deletion after 30 days without sign-in) belongs to phase D10, where the periodic job is written, and the
administrator's one-time reset code of AUTH-09 to phase D4, with the administration routes. Every case runs on SQLite
and PostgreSQL 16 and does not depend on DF_AUTH_MODE: the mode is set explicitly per client.
"""
from __future__ import annotations

import logging
import re
import socket
import statistics
import time
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from api import mail
from db.models import AppSetting, AppUser, AuditLog, EmailOutbox, EmailToken, Project, ProjectMember, UserSession
from db.session import make_engine, make_session_factory
from tests.conftest import mk_client, settings_for

PASSWORD = 'correct horse battery staple'
OTHER = 'a different long passphrase'
TOKEN = re.compile(r'#token=([A-Za-z0-9_-]{43})')
CANARY = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'
ACCOUNT_ROUTES = [('post', '/v1/auth/register'), ('post', '/v1/auth/verify'), ('post', '/v1/auth/login'),
                  ('post', '/v1/auth/logout'), ('post', '/v1/auth/password'), ('post', '/v1/auth/password-reset'),
                  ('post', '/v1/auth/password-reset/confirm'), ('delete', '/v1/auth/me')]


# --- helpers ------------------------------------------------------------------------------------------------------

class Db:
    def __init__(self, url: str):
        self.engine = make_engine(url)
        self.factory = make_session_factory(self.engine)

    def __call__(self):
        return self.factory()


@pytest.fixture()
def env(mini, dbcopy, tmp_path):
    """An accounts-mode client on a private database, and direct access to that database."""
    c, app = mk_client(mini, dbcopy, auth_mode='accounts', workspace_dir=tmp_path / 'ws')
    db = Db(dbcopy)
    yield {'c': c, 'app': app, 'db': db, 'url': dbcopy, 'mini': mini, 'tmp': tmp_path}
    app.state.core.engine.dispose()
    db.engine.dispose()


def accounts_client(env, **kw):
    c, app = mk_client(env['mini'], env['url'], auth_mode='accounts', workspace_dir=env['tmp'] / 'ws', **kw)
    return c


def outbox(db, address: str | None = None) -> list[EmailOutbox]:
    with db() as s:
        q = select(EmailOutbox).order_by(EmailOutbox.created_at)
        if address is not None:
            q = q.where(EmailOutbox.to_address == address)
        return list(s.scalars(q).all())


def last_token(db, address: str) -> str:
    msgs = outbox(db, address)
    assert msgs, 'no message for this address'
    m = TOKEN.search(msgs[-1].body or '')
    assert m, 'no link in the message'
    return m.group(1)


_ANA: dict[str, str] = {}


def ANA() -> str:  # noqa: N802 - reads like a constant at the call sites
    """Ana's user id in the current case's database (set by make_active); the miniature database may hold other
    accounts and sessions when the suite runs with DF_AUTH_MODE=accounts."""
    return _ANA.get('id', '')


def register(c, email='Ana@Example.org', name='Ana', password=PASSWORD):
    return c.post('/v1/auth/register', json={'email': email, 'display_name': name, 'password': password})


def make_active(env, email='ana@example.org', name='Ana', password=PASSWORD) -> str:
    assert register(env['c'], email, name, password).status_code == 202
    assert env['c'].post('/v1/auth/verify', json={'token': last_token(env['db'], email)}).status_code == 204
    with env['db']() as s:
        uid = s.scalar(select(AppUser.user_id).where(AppUser.email == email))
    if email == 'ana@example.org':
        _ANA['id'] = uid
    return uid


def login(c, email='ana@example.org', password=PASSWORD):
    return c.post('/v1/auth/login', json={'email': email, 'password': password})


def audit(db, action: str | None = None) -> list[AuditLog]:
    with db() as s:
        q = select(AuditLog).order_by(AuditLog.event_id)
        if action:
            q = q.where(AuditLog.action == action)
        return list(s.scalars(q).all())


# --- AUTH-01: the local mode is unchanged -------------------------------------------------------------------------

def test_auth01_local_mode_has_no_account_routes(mini, dbcopy, tmp_path):
    c, app = mk_client(mini, dbcopy, auth_mode='local', workspace_dir=tmp_path / 'ws')
    none = c.get('/v1/no-such-route').json()
    for method, path in ACCOUNT_ROUTES:
        r = c.request(method.upper(), path, json={})
        assert r.status_code == 404 and r.json() == none, path        # exactly like a route that does not exist
        assert 'set-cookie' not in r.headers
    me = c.get('/v1/auth/me')
    assert me.status_code == 200 and me.json() == {'mode': 'local', 'user_id': None, 'email': None,
                                                   'display_name': 'Local operator', 'role': 'local_operator'}
    pid = c.post('/v1/projects', json={'name': 'still open'}).json()['project_id']   # no sign-in asked anywhere
    assert c.get(f'/v1/projects/{pid}').status_code == 200
    assert settings_for(mini, dbcopy).auth_mode in ('local', 'accounts')             # the suite's own mode is free
    app.state.core.engine.dispose()


def test_auth01_default_mode_is_local(monkeypatch):
    from api.config import Settings
    monkeypatch.delenv('DF_AUTH_MODE', raising=False)
    assert Settings().auth_mode == 'local'


# --- AUTH-02: registration and verification -----------------------------------------------------------------------

def test_auth02_register_verify_then_sign_in(env):
    c, db = env['c'], env['db']
    r = register(c)
    assert r.status_code == 202 and r.json()['status'] == 'accepted'
    with db() as s:
        user = s.scalar(select(AppUser).where(AppUser.email == 'ana@example.org'))
        assert user.email == 'ana@example.org' and user.state == 'pending' and user.role == 'researcher'
    assert login(c).status_code == 401                                     # not usable before verification
    assert len(outbox(db, 'ana@example.org')) == 1
    token = last_token(db, 'ana@example.org')
    with db() as s:
        stored = s.scalar(select(EmailToken.token_hash))
        assert stored != token and len(stored) == 64                       # only the hash is stored
    assert c.post('/v1/auth/verify', json={'token': token}).status_code == 204
    again = c.post('/v1/auth/verify', json={'token': token})
    assert again.status_code == 400 and again.json()['code'] == 'INVALID_TOKEN'       # works once
    assert c.post('/v1/auth/verify', json={'token': 'A' * 43}).json()['code'] == 'INVALID_TOKEN'   # forged
    assert c.post('/v1/auth/verify', json={'token': 'short'}).status_code == 400
    assert login(c).status_code == 200
    assert [e.action for e in audit(db) if e.action in ('registered', 'email_verified', 'login')] == \
        ['registered', 'email_verified', 'login']


def test_auth02_expired_link_and_control_characters(env):
    c, db = env['c'], env['db']
    register(c)
    token = last_token(db, 'ana@example.org')
    with db() as s, s.begin():
        row = s.scalar(select(EmailToken))
        row.created_at = row.created_at - timedelta(days=3)
        row.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    assert c.post('/v1/auth/verify', json={'token': token}).json()['code'] == 'INVALID_TOKEN'
    for field, value in (('display_name', 'An\x00a'), ('email', 'b\x07@example.org')):
        body = {'email': 'b@example.org', 'display_name': 'B', 'password': PASSWORD, field: value}
        r = c.post('/v1/auth/register', json=body)
        assert r.status_code == 422 and r.json()['field'] == field
    with db() as s:
        assert s.scalar(select(AppUser).where(AppUser.email == 'b@example.org')) is None


# --- AUTH-03: no account enumeration, the cap, the rate limit -----------------------------------------------------

def test_auth03_existing_address_same_answer_and_unchanged(env):
    c, db = env['c'], env['db']
    first = register(c, 'cy@example.org', 'Cy')
    make_active(env, 'dee@example.org', 'Dee')
    sent = len(outbox(db, 'dee@example.org'))
    again = register(c, 'DEE@example.org', 'Someone else', OTHER)
    assert again.status_code == first.status_code == 202 and again.json() == first.json()
    assert len(outbox(db, 'dee@example.org')) == sent                      # an active account gets nothing
    assert login(c, 'dee@example.org').status_code == 200                  # old password still works
    assert login(c, 'dee@example.org', OTHER).status_code == 401
    with db() as s:
        assert s.scalar(select(AppUser.display_name).where(AppUser.email == 'dee@example.org')) == 'Dee'
    register(c, 'cy@example.org', 'Cy')                                     # still pending: a fresh link
    assert len(outbox(db, 'cy@example.org')) == 2
    with db() as s:                                                          # each link for its own registration
        assert len(s.scalars(select(EmailToken).where(EmailToken.used_at.is_(None))).all()) == 2


def test_auth03_account_cap_and_rate_limit(env):
    c, db = env['c'], env['db']
    register(c, 'one@example.org', 'One')
    with db() as s, s.begin():
        s.add(AppSetting(key='account_cap', value=1, updated_at=datetime.now(UTC)))
    r = register(c, 'two@example.org', 'Two')
    assert r.status_code == 403 and r.json()['code'] == 'REGISTRATION_CLOSED'
    with db() as s:
        assert s.scalar(select(AppUser).where(AppUser.email == 'two@example.org')) is None
    limited = accounts_client(env, rate_limit_register=2)
    codes = [register(limited, f'x{i}@example.org', 'X').status_code for i in range(3)]
    assert codes[-1] == 429


# --- AUTH-04: Argon2id, the password rules, no network ------------------------------------------------------------

def test_auth04_argon2id_and_password_rules(env, monkeypatch):
    def no_network(*_a, **_k):
        raise AssertionError('a network connection was attempted')
    monkeypatch.setattr(socket, 'create_connection', no_network)
    monkeypatch.setattr(socket.socket, 'connect', no_network)
    c, db = env['c'], env['db']
    make_active(env)
    assert login(c).status_code == 200
    with db() as s:
        assert s.scalar(select(AppUser.password_hash).where(AppUser.email == 'ana@example.org')).startswith('$argon2id$')
    many = accounts_client(env, rate_limit_register=100)           # the registration bucket is 5 per minute
    for weak in ('short pass', 'password1234', 'aaaaaaaaaaaaaaa', 'qwertyuiopasdf', 'eve.lastname12345'):
        r = register(many, 'eve.lastname@example.org', 'Eve', weak)
        assert r.status_code == 422 and r.json()['code'] == 'WEAK_PASSWORD' and weak not in r.text


# --- AUTH-05: the cookie and the stored hash ----------------------------------------------------------------------

def test_auth05_cookie_flags_and_only_a_hash_is_stored(env, caplog):
    caplog.set_level(logging.DEBUG)
    make_active(env)
    r = login(env['c'])
    cookie = r.headers['set-cookie']
    token = re.search(r'df_session=([^;]+)', cookie).group(1)
    low = cookie.lower()
    assert 'httponly' in low and 'samesite=lax' in low and 'path=/' in low and 'secure' not in low
    with env['db']() as s:
        assert s.scalar(select(UserSession.session_id_hash).where(UserSession.user_id == ANA())) not in (None, token)
    assert token not in caplog.text and PASSWORD not in caplog.text
    secure = accounts_client(env, session_secure=True)
    assert 'secure' in login(secure).headers['set-cookie'].lower()


# --- AUTH-06: expiry, sign-out, lock ------------------------------------------------------------------------------

def test_auth06_expiry_sign_out_and_lock(env):
    c, db = env['c'], env['db']
    make_active(env)
    login(c)
    assert c.get('/v1/auth/me').json()['email'] == 'ana@example.org'
    with db() as s, s.begin():                                             # sliding limit passed
        s.scalar(select(UserSession).where(UserSession.user_id == ANA())).last_seen_at = (
            datetime.now(UTC) - timedelta(days=8))
    r = c.get('/v1/auth/me')
    assert r.status_code == 401 and r.json()['code'] == 'AUTH_REQUIRED'
    with db() as s:
        assert s.scalar(select(UserSession).where(UserSession.user_id == ANA())) is None   # the stale session is removed
    login(c)
    with db() as s, s.begin():                                             # absolute limit passed
        row = s.scalar(select(UserSession).where(UserSession.user_id == ANA()))
        row.created_at = datetime.now(UTC) - timedelta(days=31)
        row.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    assert c.get('/v1/auth/me').status_code == 401
    login(c)
    old = c.cookies.get('df_session')
    assert c.post('/v1/auth/logout').status_code == 204
    with db() as s:
        assert s.scalar(select(UserSession).where(UserSession.user_id == ANA())) is None
    c.cookies.set('df_session', old)
    assert c.get('/v1/auth/me').status_code == 401                         # the old cookie is refused
    login(c)
    with db() as s, s.begin():
        s.scalar(select(AppUser).where(AppUser.email == 'ana@example.org')).state = 'locked'
    assert c.get('/v1/auth/me').status_code == 401 and login(c).status_code == 401


# --- AUTH-07: password guessing -----------------------------------------------------------------------------------

def test_auth07_lock_after_five_failures_and_same_answer(env):
    c, db = env['c'], env['db']
    make_active(env)
    unknown = login(c, 'nobody@example.org', OTHER)
    wrong = [login(c, password=OTHER) for _ in range(5)]
    assert all(r.status_code == 401 for r in wrong) and unknown.status_code == 401
    assert unknown.json() == wrong[0].json()                               # no hint that the address exists
    locked = login(c)
    assert locked.status_code == 401 and locked.json() == unknown.json()   # right password, still locked
    with db() as s, s.begin():
        s.scalar(select(AppUser).where(AppUser.email == 'ana@example.org')).locked_until = (
            datetime.now(UTC) - timedelta(seconds=1))
    assert login(c).status_code == 200
    assert len(audit(db, 'login_failed')) == 7 and len(audit(db, 'login_locked')) == 1


def test_auth07_buckets_and_timing(env):
    make_active(env)
    by_email = accounts_client(env, rate_limit_login=3)
    codes = [login(by_email, password=OTHER).status_code for _ in range(4)]
    assert codes[:3] == [401, 401, 401] and codes[3] == 429

    def took(email):
        out = []
        for _ in range(3):
            t = time.perf_counter()
            login(accounts_client(env), email, OTHER)
            out.append(time.perf_counter() - t)
        return statistics.median(out)
    known, unknown = took('ana@example.org'), took('nobody@example.org')
    assert unknown >= 0.3 * known                                         # the unknown address is hashed too


# --- AUTH-08: changing the password -------------------------------------------------------------------------------

def test_auth08_change_password_ends_other_sessions(env):
    a, b = env['c'], accounts_client(env)
    make_active(env)
    login(a), login(b)
    wrong = a.post('/v1/auth/password', json={'current_password': OTHER, 'new_password': 'another fine passphrase'})
    assert wrong.status_code == 401 and wrong.json()['code'] == 'INVALID_CREDENTIALS'
    r = a.post('/v1/auth/password', json={'current_password': PASSWORD, 'new_password': 'another fine passphrase'})
    assert r.status_code == 204
    assert a.get('/v1/auth/me').status_code == 200 and b.get('/v1/auth/me').status_code == 401
    assert login(b, password='another fine passphrase').status_code == 200
    assert accounts_client(env).post('/v1/auth/password', json={
        'current_password': PASSWORD, 'new_password': OTHER}).json()['code'] == 'AUTH_REQUIRED'


# --- AUTH-09: password reset by e-mail ----------------------------------------------------------------------------

def test_auth09_reset_by_email(env):
    c, db = env['c'], env['db']
    make_active(env)
    login(c)
    before = len(outbox(db))
    known = c.post('/v1/auth/password-reset', json={'email': 'ana@example.org'})
    unknown = c.post('/v1/auth/password-reset', json={'email': 'nobody@example.org'})
    assert known.status_code == unknown.status_code == 202 and known.json() == unknown.json()
    assert len(outbox(db)) == before + 1 and outbox(db)[-1].to_address == 'ana@example.org'
    token = last_token(db, 'ana@example.org')
    weak = c.post('/v1/auth/password-reset/confirm', json={'token': token, 'new_password': 'password1234'})
    assert weak.json()['code'] == 'WEAK_PASSWORD'
    ok = c.post('/v1/auth/password-reset/confirm', json={'token': token, 'new_password': 'a brand new passphrase'})
    assert ok.status_code == 204                                           # a weak attempt did not burn the link
    assert c.get('/v1/auth/me').status_code == 401                         # every session ended
    assert c.post('/v1/auth/password-reset/confirm', json={
        'token': token, 'new_password': 'yet another passphrase'}).json()['code'] == 'INVALID_TOKEN'
    assert login(c, password='a brand new passphrase').status_code == 200


# --- AUTH-10: deleting an account ---------------------------------------------------------------------------------

def test_auth10_delete_account_transfers_or_deletes(env):
    c, db = env['c'], env['db']
    owner = make_active(env)
    editor_old = make_active(env, 'ed1@example.org', 'Ed One')
    editor_new = make_active(env, 'ed2@example.org', 'Ed Two')
    viewer = make_active(env, 'vi@example.org', 'Vi')
    t0 = datetime(2026, 11, 1, tzinfo=UTC)
    shared, alone, foreign = (str(uuid.uuid4()) for _ in range(3))
    with db() as s, s.begin():
        s.add(Project(project_id=shared, name='shared', owner_id=owner, created_at=t0, updated_at=t0))
        s.add(Project(project_id=alone, name='alone', owner_id=owner, created_at=t0, updated_at=t0))
        s.add(Project(project_id=foreign, name='foreign', owner_id=viewer, created_at=t0, updated_at=t0))
        s.flush()
        s.add_all([
            ProjectMember(project_id=shared, user_id=editor_new, role='editor', state='active', created_at=t0,
                          accepted_at=t0 + timedelta(days=2)),
            ProjectMember(project_id=shared, user_id=editor_old, role='editor', state='active', created_at=t0,
                          accepted_at=t0 + timedelta(days=1)),
            ProjectMember(project_id=alone, user_id=viewer, role='viewer', state='active', created_at=t0,
                          accepted_at=t0),
            ProjectMember(project_id=foreign, user_id=owner, role='editor', state='active', created_at=t0,
                          accepted_at=t0),
        ])
    (env['tmp'] / 'ws' / alone).mkdir(parents=True)
    (env['tmp'] / 'ws' / alone / 'f.csv').write_text('x')
    login(c)
    assert c.request('DELETE', '/v1/auth/me', json={'password': OTHER}).json()['code'] == 'INVALID_CREDENTIALS'
    ask = c.request('DELETE', '/v1/auth/me', json={'password': PASSWORD})
    assert ask.status_code == 409 and ask.json()['code'] == 'CONFIRMATION_REQUIRED'
    assert ask.json()['dependencies'] == {'projects_transferred': 1, 'projects_deleted': 1, 'memberships': 1}
    with db() as s:
        assert s.get(AppUser, owner) is not None                           # nothing happened yet
    r = c.request('DELETE', '/v1/auth/me?confirm=true', json={'password': PASSWORD})
    assert r.status_code == 204
    with db() as s:
        assert s.get(AppUser, owner) is None
        assert s.get(Project, shared).owner_id == editor_old              # the longest-standing editor
        assert s.get(ProjectMember, (shared, editor_old)) is None
        assert s.get(ProjectMember, (shared, editor_new)).role == 'editor'
        assert s.get(Project, alone) is None
        assert s.get(Project, foreign).owner_id == viewer
        assert s.get(ProjectMember, (foreign, owner)) is None
        assert s.scalar(select(UserSession).where(UserSession.user_id == owner)) is None
    assert not (env['tmp'] / 'ws' / alone).exists()
    assert c.get('/v1/auth/me').status_code == 401
    done = audit(db, 'account_deleted')[-1]
    assert done.detail == {'projects_transferred': 1, 'projects_deleted': 1, 'memberships': 1}


# --- AUTH-12: e-mail content and the SMTP back end ----------------------------------------------------------------

def test_auth12_messages_carry_links_only_and_smtp_reads_the_environment(env, monkeypatch):
    c, db = env['c'], env['db']
    make_active(env)
    c.post('/v1/auth/password-reset', json={'email': 'ana@example.org'})
    for m in outbox(db):
        assert CANARY not in m.body and PASSWORD not in m.body
        assert TOKEN.search(m.body) and m.body.count('http') == 1
    sent = []

    class FakeSMTP:
        def __init__(self, host, port, timeout):
            sent.append(('connect', host, port))

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def starttls(self, context):
            sent.append(('starttls',))

        def login(self, user, password):
            sent.append(('login', user, password))

        def send_message(self, msg):
            sent.append(('send', msg['To'], msg['Subject']))
    monkeypatch.setattr(mail.smtplib, 'SMTP', FakeSMTP)
    monkeypatch.setenv('DF_SMTP_HOST', 'smtp.invalid')
    monkeypatch.setenv('DF_SMTP_USERNAME', 'demo')
    monkeypatch.setenv('DF_SMTP_PASSWORD', 'from-the-environment')
    from api.config import Settings
    s = Settings(database_url=env['url'], auth_mode='accounts', mail_backend='smtp')
    assert mail.deliver_pending(db.factory, s) == 2
    assert ('connect', 'smtp.invalid', 587) in sent and ('login', 'demo', 'from-the-environment') in sent
    assert all(m.sent_at is not None and m.body is None for m in outbox(db))         # the link is not kept
    outbox_only = Settings(database_url=env['url'], auth_mode='accounts')
    assert outbox_only.mail_backend == 'outbox' and mail.deliver_pending(db.factory, outbox_only) == 0


# --- AUTH-13: the audit log holds no personal data ----------------------------------------------------------------

def test_auth13_audit_and_logs_hold_no_address_password_or_token(env, caplog):
    caplog.set_level(logging.DEBUG)
    c, db = env['c'], env['db']
    make_active(env)
    login(c, password=OTHER)
    login(c)
    c.post('/v1/auth/password', json={'current_password': PASSWORD, 'new_password': 'another fine passphrase'})
    c.post('/v1/auth/password-reset', json={'email': 'ana@example.org'})
    c.post('/v1/auth/logout')
    tokens = [m.group(1) for m in (TOKEN.search(x.body or '') for x in outbox(db)) if m]
    entries = audit(db)
    text = repr([(e.action, e.actor_id, e.target_id, e.detail) for e in entries]) + caplog.text
    for secret in ('ana@example.org', PASSWORD, 'another fine passphrase', *tokens):
        assert secret not in text
    assert not re.search(r'[ACDEFGHIKLMNPQRSTVWY]{28}', text)
    actions = [e.action for e in entries]
    for expected in ('registered', 'email_verified', 'login_failed', 'login', 'password_changed',
                     'password_reset_requested', 'logout'):
        assert actions.count(expected) == 1, expected


# --- AUTH-14: cross-site writes -----------------------------------------------------------------------------------

@pytest.mark.parametrize('mode', ['local', 'accounts'])
def test_auth14_cross_site_writes_refused_in_both_modes(mini, dbcopy, tmp_path, mode):
    c, app = mk_client(mini, dbcopy, auth_mode=mode, workspace_dir=tmp_path / 'ws')
    bad = [{'origin': 'https://evil.example'}, {'sec-fetch-site': 'cross-site'}]
    for headers in bad:
        for method, path in [('POST', '/v1/projects'), *[(m.upper(), p) for m, p in ACCOUNT_ROUTES]]:
            r = c.request(method, path, json={}, headers=headers)
            assert r.status_code == 403, (mode, path, headers)
    if mode == 'accounts':
        r = c.post('/v1/auth/login', content=b'email=a&password=b',
                   headers={'content-type': 'application/x-www-form-urlencoded'})
        assert r.status_code == 415
    app.state.core.engine.dispose()


# --- D6 security review (30 Nov 2026): pre-registration of someone else's address ---------------------------------

def test_auth03_preregistration_cannot_hijack_the_owner_of_the_address(env):
    """An attacker registers victim@… with their own password and waits. The victim registers later and follows the
    link they just received: the account must open with the victim's password, never the attacker's, and the
    attacker's earlier link stops working once the address is confirmed (DEVIATIONS §38)."""
    c, db = env['c'], env['db']
    assert register(c, 'victim@example.org', 'Mallory', 'attacker chosen passphrase').status_code == 202
    attacker_link = last_token(db, 'victim@example.org')
    assert register(c, 'victim@example.org', 'Victim', PASSWORD).status_code == 202
    victim_link = last_token(db, 'victim@example.org')
    assert victim_link != attacker_link
    assert c.post('/v1/auth/verify', json={'token': victim_link}).status_code == 204
    assert login(c, 'victim@example.org', 'attacker chosen passphrase').status_code == 401
    ok = login(c, 'victim@example.org', PASSWORD)
    assert ok.status_code == 200 and ok.json()['display_name'] == 'Victim'
    assert c.post('/v1/auth/verify', json={'token': attacker_link}).json()['code'] == 'INVALID_TOKEN'
    with db() as s:
        assert s.scalar(select(EmailToken.password_hash).where(EmailToken.password_hash.is_not(None))) is None


def test_auth01_who_am_i_does_not_spend_the_reference_budget(mini, dbcopy, tmp_path):
    """Every page load asks GET /v1/auth/me; it must not count against the shared per-client budget, or block D
    would shrink what the local mode could do before it (R-11; seen as 429 in the real-backend e2e, D6)."""
    c, app = mk_client(mini, dbcopy, auth_mode='local', workspace_dir=tmp_path / 'ws', rate_limit_reference=3)
    for _ in range(10):
        assert c.get('/v1/auth/me').status_code == 200
    assert [c.get('/v1/models').status_code for _ in range(4)] == [200, 200, 200, 429]
    app.state.core.engine.dispose()


# --- AUTH-11 (D10): inactivity -----------------------------------------------------------------------------------

def _idle(db, email: str, days: int) -> None:
    with db() as s, s.begin():
        u = s.scalar(select(AppUser).where(AppUser.email == email))
        u.last_seen_at = datetime.now(UTC) - timedelta(days=days)


def test_auth11_notice_at_25_days_signin_cancels_deletion_at_30(env):
    from api import auth as A
    c, db, core = env['c'], env['db'], env['app'].state.core
    owner = make_active(env)
    member = make_active(env, 'mem@example.org', 'Mem')
    t0 = datetime(2026, 11, 1, tzinfo=UTC)
    pid = str(uuid.uuid4())
    with db() as s, s.begin():
        s.add(Project(project_id=pid, name='owned', owner_id=owner, created_at=t0, updated_at=t0))
        s.flush()
        s.add(ProjectMember(project_id=pid, user_id=member, role='viewer', state='active', created_at=t0,
                            accepted_at=t0))
    now = datetime.now(UTC) + timedelta(minutes=1)          # a little after the idle times set below
    _idle(db, 'ana@example.org', 24)
    assert A.sweep_inactive(core, now)['noticed'] == 0
    _idle(db, 'ana@example.org', 25)
    assert A.sweep_inactive(core, now) == {'noticed': 1, 'deleted': 0, 'unconfirmed_removed': 0}
    notices = [m for m in outbox(db) if m.template in ('deletion_notice', 'member_notice')]
    assert sorted(m.to_address for m in notices) == ['ana@example.org', 'mem@example.org']
    assert all('owned' not in (m.body or '') for m in notices)                # no project name in mail (FR-79)
    assert A.sweep_inactive(core, now)['noticed'] == 0                         # only once
    assert login(c).status_code == 200                                         # signing in cancels it
    with db() as s:
        assert s.get(AppUser, owner).deletion_notice_at is None
    # idle again: noticed, then deleted five days later
    _idle(db, 'ana@example.org', 25)
    A.sweep_inactive(core, now)
    _idle(db, 'ana@example.org', 30)
    assert A.sweep_inactive(core, now + timedelta(days=5))['deleted'] == 1
    with db() as s:
        assert s.get(AppUser, owner) is None and s.get(Project, pid) is None    # no editor: the project went too
        assert s.get(AppUser, member) is not None


def test_auth11_unconfirmed_addresses_are_removed_and_administrators_never(env):
    from api import auth as A
    core, db = env['app'].state.core, env['db']
    register(env['c'], 'never@example.org', 'Never')
    with db() as s, s.begin():
        s.scalar(select(AppUser).where(AppUser.email == 'never@example.org')).created_at = (
            datetime.now(UTC) - timedelta(days=31))
        s.add(AppUser(user_id=str(uuid.uuid4()), email='root@example.org', display_name='Root', password_hash='h',
                      role='admin', state='active', created_at=datetime.now(UTC) - timedelta(days=400),
                      last_seen_at=datetime.now(UTC) - timedelta(days=400)))
    out = A.sweep_inactive(core)
    assert out['unconfirmed_removed'] == 1 and out['noticed'] == 0
    with db() as s:
        assert s.scalar(select(AppUser).where(AppUser.email == 'never@example.org')) is None
        assert s.scalar(select(AppUser).where(AppUser.email == 'root@example.org')) is not None
