"""RBAC-01…12 (block D phase D4; SRS FR-80…88, access table of SRS §3; test-plan §6.3).

RBAC-01 is generated from `app.routes`: every route and method of the application must appear in `EXPECT` below,
which restates the access table of the SRS independently of `api/access.py`, and every actor must get what the
table says. A route added without a line here fails the test. Runs on SQLite and PostgreSQL 16, in the accounts
mode whatever DF_AUTH_MODE the suite runs with; RBAC-12 also checks the local mode.
"""
from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import event, func, select

from api import access, passwords
from api.worker import from_core
from db.models import AnalysisRun, AppUser, EmailOutbox, JobItem, PredictionRun, Project, ProjectMember, UserSession
from db.session import make_engine, make_session_factory
from tests.conftest import mk_client

SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'
SEQ2 = 'MKTAYIAKQRQISFVKSHFSRQLEERLG'
PASSWORD = 'correct horse battery staple'
HASH = passwords.hash_password(PASSWORD)
SAMPLE = ('P12345', 1)
OTHER_TILE = ('P12345', 3)
ACTORS = ('guest', 'outsider', 'invitee', 'viewer', 'editor', 'owner', 'admin')
CSV = (f'peptide_id,wt_sequence,position,wt_aa,mut_aa,observed_value,replicate_id\n'
       f'p,{SEQ},1,D,A,0.5,r1\np,{SEQ},2,I,A,0.1,r1\np,{SEQ},3,M,A,0.2,r1\n')
META = {'name': 'obs', 'assay': 'GPS', 'endpoint': 'delta_psi', 'units': 'PSI', 'source': 'lab',
        'reference_description': 'ref', 'compatibility': 'zhang_gps_dpsi'}

# The access table of SRS §3, route by route. Kinds:
#   public      everyone
#   self_any    account routes anyone may call (they answer for themselves)
#   self_user   account routes for a signed-in caller
#   user        any signed-in account
#   guest_ref   reference read; a guest only for the sample tiles (called here with another tile)
#   admin       administrators
#   off         404 for everyone in the accounts mode
#   read/write/owner   project role: viewer / editor / owner
EXPECT_KIND = {
    ('GET', '/healthz'): 'public', ('GET', '/v1/models'): 'public', ('GET', '/v1/models/{model_id}'): 'public',
    ('GET', '/v1/sources'): 'public', ('GET', '/v1/sources/clinvar'): 'public',
    ('GET', '/v1/demo'): 'public',
    ('POST', '/v1/predict'): 'user',                        # with a typed sequence; sample tiles in RBAC-08
    ('POST', '/v1/export'): 'user', ('GET', '/v1/proteins'): 'user',
    ('GET', '/v1/proteins/{uniprot_id}/tiles'): 'user',      # called with a protein that has no sample tile
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/measured'): 'guest_ref',
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/clinvar'): 'guest_ref',
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/features'): 'guest_ref',
    ('GET', '/v1/proteins/{uniprot_id}/structure'): 'user',
    ('GET', '/v1/proteins/{uniprot_id}/structure/file'): 'user',
    ('POST', '/v1/runs'): 'off', ('GET', '/v1/runs/{run_id}'): 'off', ('GET', '/v1/runs/{run_id}/export'): 'off',
    ('GET', '/v1/auth/me'): 'self_user', ('DELETE', '/v1/auth/me'): 'self_user',
    ('POST', '/v1/auth/register'): 'self_any', ('POST', '/v1/auth/verify'): 'self_any',
    ('POST', '/v1/auth/login'): 'self_any', ('POST', '/v1/auth/logout'): 'self_any',
    ('POST', '/v1/auth/password'): 'self_user', ('POST', '/v1/auth/password-reset'): 'self_any',
    ('POST', '/v1/auth/password-reset/confirm'): 'self_any',
    ('GET', '/v1/auth/invitations'): 'user', ('POST', '/v1/auth/invitations/{project_id}/{decision}'): 'user',
    ('GET', '/v1/auth/usage'): 'user',
    ('GET', '/v1/admin/status'): 'admin', ('POST', '/v1/admin/registry/reload'): 'admin',
    ('GET', '/v1/admin/users'): 'admin', ('PATCH', '/v1/admin/users/{user_id}'): 'admin',
    ('PUT', '/v1/admin/users/{user_id}/quota'): 'admin', ('POST', '/v1/admin/users/{user_id}/reset-code'): 'admin',
    ('GET', '/v1/admin/audit'): 'admin', ('GET', '/v1/admin/settings'): 'admin', ('PUT', '/v1/admin/settings'): 'admin',
    ('GET', '/v1/admin/sessions'): 'admin', ('DELETE', '/v1/admin/users/{user_id}/sessions'): 'admin',
    ('GET', '/v1/admin/usage'): 'admin', ('GET', '/v1/admin/mail'): 'admin',
    ('GET', '/v1/projects'): 'user', ('POST', '/v1/projects'): 'user', ('POST', '/v1/projects/package'): 'user',
    ('GET', '/v1/projects/{project_id}'): 'read', ('PATCH', '/v1/projects/{project_id}'): 'owner',
    ('DELETE', '/v1/projects/{project_id}'): 'owner', ('GET', '/v1/projects/{project_id}/package'): 'owner',
    ('GET', '/v1/projects/{project_id}/members'): 'read', ('POST', '/v1/projects/{project_id}/members'): 'owner',
    ('PATCH', '/v1/projects/{project_id}/members/{user_id}'): 'owner',
    ('DELETE', '/v1/projects/{project_id}/members/{user_id}'): 'remove',  # someone else; leaving is RBAC-06
    ('GET', '/v1/projects/{project_id}/analyses'): 'read', ('POST', '/v1/projects/{project_id}/analyses'): 'write',
    ('GET', '/v1/projects/{project_id}/jobs'): 'read', ('POST', '/v1/projects/{project_id}/jobs'): 'write',
    ('GET', '/v1/projects/{project_id}/datasets'): 'read', ('POST', '/v1/projects/{project_id}/datasets'): 'write',
    ('POST', '/v1/projects/{project_id}/datasets/mavedb'): 'write',
    ('GET', '/v1/projects/{project_id}/model-comparisons'): 'read',
    ('GET', '/v1/projects/{project_id}/agreement'): 'read',
    ('POST', '/v1/analyses/compare'): 'read',                # both ids in the body, save=false
    ('GET', '/v1/analyses/{analysis_id}'): 'read', ('DELETE', '/v1/analyses/{analysis_id}'): 'owner',
    ('GET', '/v1/analyses/{analysis_id}/report'): 'read', ('GET', '/v1/analyses/{analysis_id}/export'): 'read',
    ('GET', '/v1/analyses/{analysis_id}/suggestions'): 'read',
    ('GET', '/v1/analyses/{analysis_id}/comparisons'): 'read',
    ('POST', '/v1/analyses/{analysis_id}/comparisons'): 'write',
    ('GET', '/v1/comparisons/{comparison_id}'): 'read',
    ('GET', '/v1/model-comparisons/{comparison_id}'): 'read',
    ('GET', '/v1/model-comparisons/{comparison_id}/export'): 'read',
    ('GET', '/v1/jobs/{job_id}'): 'read', ('GET', '/v1/jobs/{job_id}/items'): 'read',
    ('GET', '/v1/jobs/{job_id}/footprint'): 'read', ('GET', '/v1/jobs/{job_id}/export'): 'read',
    ('POST', '/v1/jobs/{job_id}/cancel'): 'write',
    ('GET', '/v1/datasets/{dataset_id}'): 'read', ('POST', '/v1/datasets/{dataset_id}'): 'write',
    ('DELETE', '/v1/datasets/{dataset_id}'): 'owner',
}

KINDS = {
    'public': dict.fromkeys(ACTORS, 'allow'),
    'self_any': dict.fromkeys(ACTORS, 'allow'),
    'self_user': {**dict.fromkeys(ACTORS, 'allow'), 'guest': 401},
    'user': {**dict.fromkeys(ACTORS, 'allow'), 'guest': 401},
    'guest_ref': {**dict.fromkeys(ACTORS, 'allow'), 'guest': 401},
    'admin': {**dict.fromkeys(ACTORS, 403), 'guest': 401, 'admin': 'allow'},
    'off': dict.fromkeys(ACTORS, 404),
    'read': {'guest': 401, 'outsider': 404, 'invitee': 404, 'viewer': 'allow', 'editor': 'allow', 'owner': 'allow',
             'admin': 404},
    'write': {'guest': 401, 'outsider': 404, 'invitee': 404, 'viewer': 403, 'editor': 'allow', 'owner': 'allow',
              'admin': 404},
    'remove': {'guest': 401, 'outsider': 404, 'invitee': 404, 'viewer': 403, 'editor': 403, 'owner': 'allow',
               'admin': 404},
    'owner': {'guest': 401, 'outsider': 404, 'invitee': 404, 'viewer': 403, 'editor': 403, 'owner': 'allow',
              'admin': 404},
}
NOT_FOUND = {'PROJECT_NOT_FOUND', 'ANALYSIS_NOT_FOUND', 'JOB_NOT_FOUND', 'DATASET_NOT_FOUND', 'COMPARISON_NOT_FOUND'}


# --- the world: one project of A shared with a viewer, an editor and a pending invitee -------------------------------

class World:
    def __init__(self, c, app, url, tmp):
        self.c, self.app, self.url, self.tmp = c, app, url, tmp
        self.engine = make_engine(url)
        self.factory = make_session_factory(self.engine)
        self.users: dict[str, str] = {}
        self.ids: dict[str, str] = {}

    def add_user(self, name: str, role: str = 'researcher') -> str:
        uid = str(uuid.uuid4())
        with self.factory() as s, s.begin():
            s.add(AppUser(user_id=uid, email=f'{name}@example.org', display_name=name.title(), password_hash=HASH,
                          role=role, state='active', created_at=datetime.now(UTC)))
        self.users[name] = uid
        return uid

    def headers(self, actor: str) -> dict:
        """A fresh session cookie per request, so a sign-out in one call does not change the next."""
        h = {'x-forwarded-for': '127.0.0.1'}
        if actor == 'guest':
            return h
        token = passwords.new_token()
        t = datetime.now(UTC)
        with self.factory() as s, s.begin():
            s.add(UserSession(session_id_hash=passwords.token_hash(token), user_id=self.users[actor], created_at=t,
                              expires_at=t + timedelta(days=30), last_seen_at=t))
        h['cookie'] = f'df_session={token}'
        return h

    def call(self, actor: str, method: str, path: str, **kw):
        self.c.cookies.clear()
        return self.c.request(method, path, headers=self.headers(actor), **kw)


@pytest.fixture()
def world(mini, dbcopy, tmp_path):
    c, app = mk_client(mini, dbcopy, auth_mode='accounts', workspace_dir=tmp_path / 'ws', trust_proxy=True,
                       demo_tiles=[f'{SAMPLE[0]}:{SAMPLE[1]}'], rate_limit_login=100000,
                       rate_limit_register=100000)
    w = World(c, app, dbcopy, tmp_path)
    for actor in ('owner', 'outsider', 'invitee', 'viewer', 'editor'):
        w.add_user(actor)
    w.add_user('admin', 'admin')
    pid = w.call('owner', 'POST', '/v1/projects', json={'name': 'Alpha secret'}).json()['project_id']
    t = datetime.now(UTC)
    with w.factory() as s, s.begin():
        for actor, role, state in (('viewer', 'viewer', 'active'), ('editor', 'editor', 'active'),
                                   ('invitee', 'editor', 'pending')):
            s.add(ProjectMember(project_id=pid, user_id=w.users[actor], role=role, state=state,
                                invited_by=w.users['owner'], created_at=t, accepted_at=t if state == 'active' else None))
    a1 = w.call('owner', 'POST', f'/v1/projects/{pid}/analyses', json={'request': {'sequence': SEQ}}).json()
    a2 = w.call('owner', 'POST', f'/v1/projects/{pid}/analyses', json={'request': {'sequence': SEQ}}).json()
    job = w.call('owner', 'POST', f'/v1/projects/{pid}/jobs',
                 json={'mode': 'peptides', 'peptides': [{'input_id': 'a', 'sequence': SEQ2}]}).json()
    ds = w.call('owner', 'POST', f'/v1/projects/{pid}/datasets', data={'metadata': json.dumps(META)},
                files={'file': ('obs.csv', CSV.encode(), 'text/csv')}).json()
    assert w.call('owner', 'POST', f'/v1/datasets/{ds["dataset_id"]}',
                  json={'action': 'commit', 'acknowledge_warnings': True}).status_code in (200, 201)
    cmp = w.call('owner', 'POST', f'/v1/analyses/{a1["analysis_id"]}/comparisons',
                 json={'dataset_id': ds['dataset_id'], 'aggregation': 'mean'}).json()
    mc = w.call('owner', 'POST', '/v1/analyses/compare',
                json={'analysis_a': a1['analysis_id'], 'analysis_b': a2['analysis_id'], 'save': True}).json()
    w.ids = {'project_id': pid, 'analysis_id': a1['analysis_id'], 'analysis_b': a2['analysis_id'],
             'job_id': job['job_id'], 'dataset_id': ds['dataset_id'], 'comparison_id': cmp['comparison_id'],
             'model_comparison_id': mc['comparison_id']}
    yield w
    app.state.core.engine.dispose()
    w.engine.dispose()


def fill(w: World, method: str, path: str) -> tuple[str, dict]:
    ids = w.ids
    values = {
        'project_id': ids['project_id'], 'analysis_id': ids['analysis_id'], 'job_id': ids['job_id'],
        'dataset_id': ids['dataset_id'],
        'comparison_id': ids['model_comparison_id'] if path.startswith('/v1/model-comparisons') else ids['comparison_id'],
        'user_id': (w.users['outsider'] if path.startswith('/v1/admin') else str(uuid.uuid4())),
        'uniprot_id': 'P99999' if path.endswith('/tiles') or '/structure' in path else OTHER_TILE[0],
        'tile_index': str(OTHER_TILE[1]), 'run_id': str(uuid.uuid4()), 'decision': 'maybe',
        'model_id': w.app.state.core.registry.default_id,
    }
    url = path.format(**{k: v for k, v in values.items() if '{' + k + '}' in path})
    kw: dict = {}
    if method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        kw['json'] = {}
    if (method, path) == ('POST', '/v1/analyses/compare'):
        kw['json'] = {'analysis_a': ids['analysis_id'], 'analysis_b': ids['analysis_b'], 'save': False}
    if (method, path) == ('POST', '/v1/predict'):
        kw['json'] = {'sequence': SEQ}
    if (method, path) == ('POST', '/v1/export'):
        kw['json'] = {'sequence': SEQ, 'format': 'json'}
    return url, kw


def verdict(r) -> object:
    try:
        body = r.json()
    except ValueError:
        body = {}
    code = body.get('code') if isinstance(body, dict) else None
    if r.status_code == 401 and code == 'AUTH_REQUIRED':
        return 401
    if r.status_code == 403 and code == 'FORBIDDEN':
        return 403
    if r.status_code == 404 and (code in NOT_FOUND or body.get('message') == 'No such route.'):
        return 404
    assert r.status_code < 500, (r.status_code, r.text[:200])
    return 'allow'


def routes(app) -> list[tuple[str, str]]:
    found = access.iter_routes(app.routes)
    assert len(found) > 50                       # the walk reached inside the included routers
    return found


# --- RBAC-01: the matrix --------------------------------------------------------------------------------------------

def test_rbac01_every_route_is_in_the_table(world):
    missing = [rt for rt in routes(world.app) if rt not in EXPECT_KIND]
    stale = [rt for rt in EXPECT_KIND if rt not in routes(world.app)]
    assert missing == [] and stale == [], {'not in the table': missing, 'no such route': stale}


def test_rbac01_matrix_endpoint_by_actor(world):
    wrong = []
    for method, path in routes(world.app):
        expect = KINDS[EXPECT_KIND[(method, path)]]
        for actor in ACTORS:
            url, kw = fill(world, method, path)
            got = verdict(world.call(actor, method, url, **kw))
            if got != expect[actor]:
                wrong.append((method, path, actor, expect[actor], got))
    assert wrong == []


# --- RBAC-02…04 -----------------------------------------------------------------------------------------------------

def test_rbac02_cross_account_access_looks_like_a_missing_id(world):
    for path, key in (('/v1/projects/{}', 'project_id'), ('/v1/analyses/{}', 'analysis_id'), ('/v1/jobs/{}', 'job_id'),
                      ('/v1/datasets/{}', 'dataset_id'), ('/v1/comparisons/{}', 'comparison_id'),
                      ('/v1/model-comparisons/{}', 'model_comparison_id')):
        real = world.call('outsider', 'GET', path.format(world.ids[key]))
        fake = world.call('outsider', 'GET', path.format(uuid.uuid4()))
        assert real.status_code == fake.status_code == 404 and real.json() == fake.json(), path


def test_rbac03_listing_and_search_hold_only_own_projects(world):
    world.call('outsider', 'POST', '/v1/projects', json={'name': 'Beta secret'})
    for sort in ('updated', 'name', 'analyses'):
        page = world.call('outsider', 'GET', f'/v1/projects?q=secret&sort={sort}').json()
        assert [p['name'] for p in page['items']] == ['Beta secret'] and page['total'] == 1
    assert world.call('outsider', 'GET', '/v1/projects').json()['total'] == 1
    assert [p['name'] for p in world.call('viewer', 'GET', '/v1/projects').json()['items']] == ['Alpha secret']
    assert world.call('invitee', 'GET', '/v1/projects').json()['total'] == 0          # pending grants nothing


def test_rbac04_roles_and_filtering_in_the_query(world):
    pid = world.ids['project_id']
    assert world.call('viewer', 'GET', f'/v1/projects/{pid}/analyses').status_code == 200
    assert world.call('viewer', 'PATCH', f'/v1/projects/{pid}', json={'name': 'x'}).json()['code'] == 'FORBIDDEN'
    assert world.call('editor', 'PATCH', f'/v1/projects/{pid}', json={'name': 'x'}).json()['code'] == 'FORBIDDEN'
    assert world.call('owner', 'PATCH', f'/v1/projects/{pid}', json={'name': 'Alpha secret'}).status_code == 200
    seen: list[str] = []
    engine = world.app.state.core.engine

    def capture(_conn, _cursor, statement, *_a):
        seen.append(statement)
    event.listen(engine, 'before_cursor_execute', capture)
    try:
        r = world.call('outsider', 'GET', f'/v1/analyses/{world.ids["analysis_id"]}')
    finally:
        event.remove(engine, 'before_cursor_execute', capture)
    assert r.status_code == 404
    reads = [s for s in seen if 'user_session' not in s and 'app_user' not in s]
    assert len(reads) == 1 and 'project_member' in reads[0] and 'owner_id' in reads[0]   # one filtered statement


# --- RBAC-05, RBAC-06: sharing --------------------------------------------------------------------------------------

def test_rbac05_invitation_flow(world):
    pid = world.ids['project_id']
    newcomer = world.add_user('newcomer')
    before = len(outbox(world))
    known = world.call('owner', 'POST', f'/v1/projects/{pid}/members', json={'email': 'newcomer@example.org',
                                                                             'role': 'viewer'})
    unknown = world.call('owner', 'POST', f'/v1/projects/{pid}/members', json={'email': 'ghost@example.org',
                                                                               'role': 'viewer'})
    assert known.status_code == unknown.status_code == 202 and known.json() == unknown.json()
    sent = outbox(world)[before:]
    assert [m.to_address for m in sent] == ['newcomer@example.org'] and 'Alpha' not in sent[0].body
    assert world.call('newcomer', 'GET', f'/v1/projects/{pid}').status_code == 404
    inv = world.call('newcomer', 'GET', '/v1/auth/invitations').json()['items']
    assert [(i['project_id'], i['role'], i['invited_by']) for i in inv] == [(pid, 'viewer', 'Owner')]
    assert world.call('newcomer', 'POST', f'/v1/auth/invitations/{pid}/accept').status_code == 204
    assert world.call('newcomer', 'GET', f'/v1/projects/{pid}').status_code == 200
    assert world.call('owner', 'PATCH', f'/v1/projects/{pid}/members/{newcomer}',
                      json={'role': 'editor'}).json()['role'] == 'editor'
    assert world.call('newcomer', 'PATCH', f'/v1/projects/{pid}', json={'name': 'n'}).json()['code'] == 'FORBIDDEN'
    assert world.call('invitee', 'POST', f'/v1/auth/invitations/{pid}/decline').status_code == 204
    with world.factory() as s:
        assert s.get(ProjectMember, (pid, world.users['invitee'])) is None
    members = world.call('viewer', 'GET', f'/v1/projects/{pid}/members').json()
    assert all(m['email'] is None for m in members['items']) and members['my_role'] == 'viewer'
    assert any(m['email'] for m in world.call('owner', 'GET', f'/v1/projects/{pid}/members').json()['items'])


def test_rbac06_owner_is_always_one_and_members_leave(world):
    pid, owner = world.ids['project_id'], world.users['owner']
    assert world.call('owner', 'DELETE', f'/v1/projects/{pid}/members/{owner}').status_code == 409
    assert world.call('editor', 'DELETE', f'/v1/projects/{pid}/members/{owner}').status_code == 409
    assert world.call('editor', 'DELETE',
                      f'/v1/projects/{pid}/members/{world.users["viewer"]}').json()['code'] == 'FORBIDDEN'
    assert world.call('viewer', 'DELETE', f'/v1/projects/{pid}/members/{world.users["viewer"]}').status_code == 204
    assert world.call('viewer', 'GET', f'/v1/projects/{pid}').status_code == 404
    assert world.call('owner', 'DELETE', f'/v1/projects/{pid}/members/{world.users["editor"]}').status_code == 204
    assert world.call('editor', 'GET', f'/v1/projects/{pid}').status_code == 404


# --- RBAC-07: the worker --------------------------------------------------------------------------------------------

def _submit(world, actor: str) -> str:
    r = world.call(actor, 'POST', f'/v1/projects/{world.ids["project_id"]}/jobs',
                   json={'mode': 'peptides', 'peptides': [{'input_id': 'w', 'sequence': SEQ2}]})
    assert r.status_code == 202, r.text
    return r.json()['job_id']


def _drain(world) -> None:
    w = from_core(world.app.state.core, 'rbac-worker')
    while w.run_once() is not None:
        pass


def _states(world, job_id) -> list[str]:
    with world.factory() as s:
        return list(s.scalars(select(JobItem.state).where(JobItem.job_id == job_id)))


def test_rbac07_worker_stops_when_the_submitter_loses_the_role(world):
    job = _submit(world, 'editor')
    with world.factory() as s, s.begin():
        s.get(ProjectMember, (world.ids['project_id'], world.users['editor'])).role = 'viewer'
    _drain(world)
    assert _states(world, job) == ['cancelled']
    with world.factory() as s:
        assert s.scalar(select(func.count()).select_from(AnalysisRun).where(AnalysisRun.job_id == job)) == 0


def test_rbac07_transfer_does_not_stop_a_remaining_editor(world):
    pid = world.ids['project_id']
    _drain(world)                                                          # the fixture's own job
    job = _submit(world, 'editor')
    world.c.cookies.clear()
    world.c.post('/v1/auth/login', json={'email': 'owner@example.org', 'password': PASSWORD})
    r = world.c.request('DELETE', '/v1/auth/me?confirm=true', json={'password': PASSWORD})
    assert r.status_code == 204, r.text
    with world.factory() as s:
        assert s.get(Project, pid).owner_id == world.users['editor']
    _drain(world)
    assert _states(world, job) == ['succeeded']


# --- RBAC-08: the guest demo ----------------------------------------------------------------------------------------

def test_rbac08_guest_only_the_sample_tiles_and_nothing_stored(world):
    def counts():
        with world.factory() as s:
            return [s.scalar(select(func.count()).select_from(t)) for t in (Project, AnalysisRun, PredictionRun)]
    before = counts()
    g = 'guest'
    ok = world.call(g, 'POST', '/v1/predict', json={'uniprot_id': SAMPLE[0], 'tile_index': SAMPLE[1]})
    assert ok.status_code == 200
    labels = ok.text.index('"domain"'), ok.text.index('"cells"')
    assert labels[0] < labels[1]                                           # the limits come before the numbers
    for body in ({'sequence': SEQ}, {'uniprot_id': OTHER_TILE[0], 'tile_index': OTHER_TILE[1]},
                 {'uniprot_id': SAMPLE[0], 'tile_index': SAMPLE[1], 'override_domain': True},
                 {'uniprot_id': SAMPLE[0], 'tile_index': SAMPLE[1], 'model_id': 'another-model'}):
        assert world.call(g, 'POST', '/v1/predict', json=body).json()['code'] == 'AUTH_REQUIRED', body
    for suffix in ('measured', 'clinvar', 'features'):
        assert world.call(g, 'GET', f'/v1/proteins/{SAMPLE[0]}/tiles/{SAMPLE[1]}/{suffix}').status_code != 401
        assert world.call(g, 'GET', f'/v1/proteins/{OTHER_TILE[0]}/tiles/{OTHER_TILE[1]}/{suffix}').status_code == 401
    assert world.call(g, 'GET', f'/v1/proteins/{SAMPLE[0]}/tiles').status_code == 200
    assert world.call(g, 'GET', '/v1/demo').json() == {'tiles': [{'uniprot_id': SAMPLE[0], 'tile_index': SAMPLE[1]}]}
    for method, path, kw in (('GET', '/v1/proteins?q=P1', {}),
                             ('POST', '/v1/export', {'json': {'uniprot_id': SAMPLE[0], 'tile_index': SAMPLE[1],
                                                              'format': 'csv'}}),
                             ('POST', '/v1/projects', {'json': {'name': 'g'}}),
                             ('POST', f'/v1/projects/{world.ids["project_id"]}/jobs', {'json': {}})):
        assert world.call(g, method, path, **kw).status_code == 401, path
    assert counts() == before


# --- RBAC-09, RBAC-10: administration -------------------------------------------------------------------------------

def test_rbac09_administrator_actions_are_audited(world):
    out = world.call('admin', 'GET', '/v1/admin/users').json()
    by_email = {u['email']: u for u in out['items']}
    with world.factory() as s:
        accounts = s.scalar(select(func.count()).select_from(AppUser))
    assert by_email['owner@example.org']['projects_owned'] == 1 and out['total'] == accounts
    target = world.users['outsider']
    world.headers('outsider')                                              # gives the outsider a live session
    assert world.call('admin', 'PATCH', f'/v1/admin/users/{target}', json={'state': 'locked'}).json()['state'] == 'locked'
    with world.factory() as s:
        assert s.scalar(select(UserSession).where(UserSession.user_id == target)) is None
    assert world.call('admin', 'PATCH', f'/v1/admin/users/{target}', json={'state': 'active'}).status_code == 200
    assert world.call('admin', 'PATCH', f'/v1/admin/users/{world.users["admin"]}',
                      json={'state': 'locked'}).status_code == 409                       # not oneself
    assert world.call('admin', 'PATCH', f'/v1/admin/users/{target}', json={'role': 'admin'}).json()['role'] == 'admin'
    q = world.call('admin', 'PUT', f'/v1/admin/users/{target}/quota', json={
        'max_projects': 2, 'max_jobs_per_day': None, 'max_items_per_job': None, 'max_storage_bytes': None}).json()
    assert q['limits']['max_projects'] == 2
    code = world.call('admin', 'POST', f'/v1/admin/users/{target}/reset-code').json()
    assert world.c.post('/v1/auth/password-reset/confirm', json={
        'token': code['token'], 'new_password': 'a fresh passphrase'}).status_code == 204
    s1 = world.call('admin', 'PUT', '/v1/admin/settings', json={'account_cap': 7, 'default_quota': {
        'max_projects': 5, 'max_jobs_per_day': 5, 'max_items_per_job': 5, 'max_storage_bytes': 1000}}).json()
    assert s1['account_cap'] == 7 and world.call('admin', 'GET', '/v1/admin/settings').json() == s1
    actions = [e['action'] for e in world.call('admin', 'GET', '/v1/admin/audit?limit=200').json()['items']]
    for a in ('user_locked', 'user_unlocked', 'role_changed', 'quota_changed', 'reset_code_issued', 'password_reset',
              'setting_changed'):
        assert a in actions, a


def test_rbac10_the_administrator_sees_counts_never_contents(world):
    for path in ('/v1/admin/users', '/v1/admin/audit', '/v1/admin/status'):
        text = world.call('admin', 'GET', path).text
        assert 'Alpha secret' not in text and SEQ not in text and SEQ2 not in text


def test_rbac10b_admin_console_sessions_usage_mail(world):
    """plan-admin-console D3-C: sessions, usage and mail are counts; revoking is audited and never one's own."""
    target = world.users['outsider']
    world.headers('outsider')                                              # a live session for the outsider
    sess = world.call('admin', 'GET', '/v1/admin/sessions').json()
    row = next(i for i in sess['items'] if i['user_id'] == target)
    assert row['sessions'] >= 1 and sess['sessions_total'] >= sess['total'] >= 1
    assert set(row) == {'user_id', 'email', 'display_name', 'sessions', 'oldest_created_at', 'last_seen_at'}
    with world.factory() as s:                                             # an expired session is not counted
        t = datetime.now(UTC)
        s.add(UserSession(session_id_hash=passwords.token_hash('expired-token'), user_id=world.users['viewer'],
                          created_at=t - timedelta(days=40), expires_at=t - timedelta(days=10),
                          last_seen_at=t - timedelta(days=11)))
        s.commit()
    expired_for = [i for i in world.call('admin', 'GET', '/v1/admin/sessions?limit=200').json()['items']
                   if i['user_id'] == world.users['viewer']]
    assert all(i['sessions'] == 1 for i in expired_for)                    # only the fresh one from `headers`
    assert world.call('admin', 'DELETE', f'/v1/admin/users/{world.users["admin"]}/sessions').status_code == 409
    assert world.call('admin', 'DELETE', f'/v1/admin/users/{uuid.uuid4()}/sessions').status_code == 404
    out = world.call('admin', 'DELETE', f'/v1/admin/users/{target}/sessions').json()
    assert out['revoked'] >= 1
    with world.factory() as s:
        assert s.scalar(select(UserSession).where(UserSession.user_id == target)) is None
    audit = world.call('admin', 'GET', '/v1/admin/audit?limit=200').json()['items']
    assert any(e['action'] == 'sessions_revoked' and e['target_id'] == target and e['detail'] == {'count': out['revoked']}
               for e in audit)

    usage = world.call('admin', 'GET', '/v1/admin/usage?days=7').json()
    assert len(usage['days']) == 7 and usage['days'][-1]['date'] == datetime.now(UTC).date().isoformat()
    assert sum(d['jobs'] for d in usage['days']) >= 1                      # the fixture submitted a job today
    assert usage['accounts']['administrators'] >= 1 and usage['accounts']['by_state']['active'] >= 6
    assert world.call('admin', 'GET', '/v1/admin/usage?days=0').status_code == 422
    assert world.call('admin', 'GET', '/v1/admin/usage?days=91').status_code == 422

    with world.factory() as s, s.begin():
        s.add(EmailOutbox(message_id=str(uuid.uuid4()), to_address='someone@example.org', template='verify',
                          body='LINK-CANARY', created_at=datetime.now(UTC) - timedelta(minutes=5), attempts=5,
                          last_error='SMTPServerDisconnected'))
    mail = world.call('admin', 'GET', '/v1/admin/mail')
    m = mail.json()
    assert m['backend'] == 'outbox' and m['smtp_configured'] is False
    assert m['waiting'] >= 1 and m['stuck'] >= 1 and m['errors'].get('SMTPServerDisconnected', 0) >= 1
    assert m['waiting_by_template']['verify'] >= 1 and m['oldest_waiting_seconds'] >= 300
    for secret in ('someone@example.org', 'LINK-CANARY', 'owner@example.org'):
        assert secret not in mail.text


def test_rbac10c_admin_filters_accounts_and_audit(world):
    users = world.call('admin', 'GET', '/v1/admin/users?q=OWNER').json()
    assert [u['email'] for u in users['items']] == ['owner@example.org'] and users['total'] == 1
    assert world.call('admin', 'GET', '/v1/admin/users?q=%25').json()['total'] == 0           # a literal %, not a wildcard
    assert {u['role'] for u in world.call('admin', 'GET', '/v1/admin/users?role=admin').json()['items']} == {'admin'}
    assert world.call('admin', 'GET', '/v1/admin/users?state=locked').json()['total'] == 0
    for bad in ('state=gone', 'role=root'):
        assert world.call('admin', 'GET', f'/v1/admin/users?{bad}').status_code == 422
    world.call('admin', 'PATCH', f'/v1/admin/users/{world.users["outsider"]}', json={'state': 'locked'})
    hits = world.call('admin', 'GET', '/v1/admin/audit?action=user_locked&days=1').json()
    assert hits['total'] >= 1 and {e['action'] for e in hits['items']} == {'user_locked'}
    assert world.call('admin', 'GET', '/v1/admin/audit?action=no_such_action').json()['total'] == 0
    assert world.call('admin', 'GET', '/v1/admin/audit?days=0').status_code == 422


# --- RBAC-11: quotas ------------------------------------------------------------------------------------------------

def _quota(world, actor, **limits):
    body = {'max_projects': None, 'max_jobs_per_day': None, 'max_items_per_job': None, 'max_storage_bytes': None}
    body.update(limits)
    assert world.call('admin', 'PUT', f'/v1/admin/users/{world.users[actor]}/quota', json=body).status_code == 200


def test_rbac11_quotas_refuse_and_change_nothing(world):
    pid = world.ids['project_id']
    _quota(world, 'owner', max_projects=1)
    r = world.call('owner', 'POST', '/v1/projects', json={'name': 'second'})
    assert r.status_code == 409 and r.json()['code'] == 'QUOTA_EXCEEDED' and 'limit 1' in r.json()['message']
    pkg = world.call('owner', 'GET', f'/v1/projects/{pid}/package').content
    imp = world.call('owner', 'POST', '/v1/projects/package', files={'file': ('p.zip', pkg, 'application/zip')})
    assert imp.json()['code'] == 'QUOTA_EXCEEDED'
    with world.factory() as s:
        assert s.scalar(select(func.count()).select_from(Project)) == 1
    _quota(world, 'owner', max_jobs_per_day=1)                             # the fixture's job is today's first
    r = world.call('editor', 'POST', f'/v1/projects/{pid}/jobs',          # a member's job counts for the owner
                   json={'mode': 'peptides', 'peptides': [{'input_id': 'x', 'sequence': SEQ2}]})
    assert r.json()['code'] == 'QUOTA_EXCEEDED'
    _quota(world, 'owner', max_items_per_job=1)
    r = world.call('owner', 'POST', f'/v1/projects/{pid}/jobs', json={'mode': 'peptides', 'peptides': [
        {'input_id': 'x', 'sequence': SEQ2}, {'input_id': 'y', 'sequence': SEQ}]})
    assert r.json()['code'] == 'QUOTA_EXCEEDED'
    _quota(world, 'owner', max_storage_bytes=10)
    r = world.call('owner', 'POST', f'/v1/projects/{pid}/datasets', data={'metadata': json.dumps(META)},
                   files={'file': ('obs.csv', CSV.encode(), 'text/csv')})
    assert r.json()['code'] == 'QUOTA_EXCEEDED'
    with world.factory() as s:
        assert s.scalar(select(func.count()).select_from(JobItem)) == 1
    usage = world.call('owner', 'GET', '/v1/auth/usage').json()
    assert usage['limits']['max_storage_bytes'] == 10 and usage['usage']['projects'] == 1


# --- RBAC-12: legacy share links ------------------------------------------------------------------------------------

def test_rbac12_share_links_off_in_accounts_unchanged_in_local(world, mini, dbcopy, tmp_path):
    for method, path in (('POST', '/v1/runs'), ('GET', f'/v1/runs/{uuid.uuid4()}'),
                         ('GET', f'/v1/runs/{uuid.uuid4()}/export')):
        r = world.call('owner', method, path, json={'sequence': SEQ} if method == 'POST' else None)
        assert r.status_code == 404 and r.json()['message'] == 'No such route.'
    local, app = mk_client(mini, dbcopy, auth_mode='local', workspace_dir=tmp_path / 'l')
    created = local.post('/v1/runs', json={'sequence': SEQ})
    assert created.status_code == 201
    assert local.get(f'/v1/runs/{uuid.uuid4()}').json()['code'] != 'INVALID_REQUEST'
    app.state.core.engine.dispose()


def outbox(world) -> list[EmailOutbox]:
    with world.factory() as s:
        return list(s.scalars(select(EmailOutbox).order_by(EmailOutbox.created_at)))


# --- D6 security review (30 Nov 2026): an analysis id in the query string ----------------------------------------

def test_rbac02_compare_with_in_the_query_is_checked_like_the_path(world):
    """`GET /v1/analyses/{id}/suggestions?compare_with=<id>` reads a second analysis; it must be one the caller can
    read, or the answer is the missing-id 404 — in JSON and in CSV (DEVIATIONS §38)."""
    pid = world.call('outsider', 'POST', '/v1/projects', json={'name': 'Beta'}).json()['project_id']
    mine = world.call('outsider', 'POST', f'/v1/projects/{pid}/analyses', json={'request': {'sequence': SEQ}}).json()
    foreign = world.ids['analysis_id']                                   # same tile sequence, A's project
    missing = world.call('outsider', 'GET', f'/v1/analyses/{mine["analysis_id"]}/suggestions?compare_with={uuid.uuid4()}')
    for fmt in ('', '&format=csv'):
        r = world.call('outsider', 'GET', f'/v1/analyses/{mine["analysis_id"]}/suggestions?compare_with={foreign}{fmt}')
        assert r.status_code == 404 and r.json() == missing.json(), fmt
    own = world.call('owner', 'GET', f'/v1/analyses/{world.ids["analysis_id"]}/suggestions'
                     f'?compare_with={world.ids["analysis_b"]}')
    assert own.status_code == 200


# --- D9 (30 Nov 2026): what the public profile may redistribute ------------------------------------------------------

def test_pub01_public_sources_need_a_redistributable_licence(world):
    """The accounts mode (the internet-facing demo) lists only sources whose redistribution flag is set **and** whose
    licence class allows public redistribution; a source marked unknown or internal-only never appears, even with
    its flag set by mistake (plan-system 8.4, R-6)."""
    from db.models import DataSource
    with world.factory() as s:
        listed = {x['source_id'] for x in world.call('guest', 'GET', '/v1/sources').json()['items']}
        rows = {r.source_id: r for r in s.scalars(select(DataSource))}
        assert listed and all(rows[i].redistribution_ok and rows[i].license_class in ('open', 'attribution_required')
                              for i in listed)
        blocked = [i for i, r in rows.items() if not r.redistribution_ok or r.license_class in ('internal_only', 'unknown')]
        assert not set(blocked) & listed
