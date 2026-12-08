"""Authorization at the API (block D phase D4; FR-80…86; SRS §3 "Access model"; db-design §10j).

Every route carries one rule in `RULES`, keyed by method and path template, and one application-wide dependency
(`enforce`) applies it before the handler runs. A route without a rule is refused with 500 in the `accounts` mode and
fails RBAC-01 in the test suite, so a new route cannot ship unclassified.

In the local mode `enforce` does nothing at all: the local operator owns every project and every route behaves as it
did before block D (R-11).

Project-scoped access is decided **in the database**: one statement joins the resource to its project and to the
caller's accepted membership, and returns no row unless the caller is the owner or an accepted member (FR-81). No
row is answered exactly like a missing id (same code, same message, 404), so ids cannot be probed. A member whose role
does not allow a write gets 403 — they already know the project exists.
"""
from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request
from sqlalchemy import and_, or_, select
from starlette.exceptions import HTTPException as StarletteHTTPException

from db.models import AnalysisJob, AnalysisRun, Comparison, ImportDataset, ModelComparison, Project, ProjectMember
from degron_footprint.errors import DomainError

from . import auth
from . import workspace_store as ws

ROLE_RANK = {'viewer': 1, 'editor': 2, 'owner': 3}


@dataclass(frozen=True)
class Rule:
    kind: str                           # public | self | user | guest_ref | guest_predict | admin | off | project
    resource: str | None = None         # project | analysis | job | dataset | comparison | model_comparison
    param: str | None = None            # the path parameter holding the id
    role: str = 'viewer'                # least role in the project


PUBLIC = Rule('public')
SELF = Rule('self')                     # the handler decides (account routes, membership answers)
USER = Rule('user')
GUEST_REF = Rule('guest_ref')           # reference reads: guests only for the bundled sample tiles (FR-84)
GUEST_PREDICT = Rule('guest_predict')   # scoring: guests only for the sample tiles, checked after parsing (FR-84)
ADMIN = Rule('admin')
OFF = Rule('off')                       # legacy share links: 404 in the accounts mode (D1-c)


def P(resource: str, role: str = 'viewer', param: str | None = None) -> Rule:
    return Rule('project', resource, param or f'{"comparison" if resource == "model_comparison" else resource}_id',
                role)


RULES: dict[tuple[str, str], Rule] = {
    ('GET', '/healthz'): PUBLIC,
    ('GET', '/v1/models'): PUBLIC,
    ('GET', '/v1/models/{model_id}'): PUBLIC,
    ('GET', '/v1/sources'): PUBLIC,
    ('GET', '/v1/sources/clinvar'): PUBLIC,
    ('GET', '/v1/demo'): PUBLIC,
    # scoring and reference data
    ('POST', '/v1/predict'): GUEST_PREDICT,
    ('POST', '/v1/export'): USER,
    ('GET', '/v1/proteins'): USER,
    ('GET', '/v1/proteins/{uniprot_id}/tiles'): GUEST_REF,
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/measured'): GUEST_REF,
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/clinvar'): GUEST_REF,
    ('GET', '/v1/proteins/{uniprot_id}/tiles/{tile_index}/features'): GUEST_REF,
    ('GET', '/v1/proteins/{uniprot_id}/structure'): GUEST_REF,
    ('GET', '/v1/proteins/{uniprot_id}/structure/file'): GUEST_REF,
    # legacy share links (FR-20, retired)
    ('POST', '/v1/runs'): OFF,
    ('GET', '/v1/runs/{run_id}'): OFF,
    ('GET', '/v1/runs/{run_id}/export'): OFF,
    # accounts
    ('GET', '/v1/auth/me'): SELF,
    ('DELETE', '/v1/auth/me'): SELF,
    ('POST', '/v1/auth/register'): SELF,
    ('POST', '/v1/auth/verify'): SELF,
    ('POST', '/v1/auth/login'): SELF,
    ('POST', '/v1/auth/logout'): SELF,
    ('POST', '/v1/auth/password'): SELF,
    ('POST', '/v1/auth/password-reset'): SELF,
    ('POST', '/v1/auth/password-reset/confirm'): SELF,
    ('GET', '/v1/auth/invitations'): USER,
    ('POST', '/v1/auth/invitations/{project_id}/{decision}'): USER,
    ('GET', '/v1/auth/usage'): USER,
    # administration (also refused at the public entry point, CON-8)
    ('GET', '/v1/admin/status'): ADMIN,
    ('POST', '/v1/admin/registry/reload'): ADMIN,
    ('GET', '/v1/admin/users'): ADMIN,
    ('PATCH', '/v1/admin/users/{user_id}'): ADMIN,
    ('PUT', '/v1/admin/users/{user_id}/quota'): ADMIN,
    ('POST', '/v1/admin/users/{user_id}/reset-code'): ADMIN,
    ('GET', '/v1/admin/audit'): ADMIN,
    ('GET', '/v1/admin/settings'): ADMIN,
    ('GET', '/v1/admin/sessions'): ADMIN,
    ('DELETE', '/v1/admin/users/{user_id}/sessions'): ADMIN,
    ('GET', '/v1/admin/usage'): ADMIN,
    ('GET', '/v1/admin/mail'): ADMIN,
    ('PUT', '/v1/admin/settings'): ADMIN,
    # projects
    ('GET', '/v1/projects'): USER,                                  # filtered by membership in the query
    ('POST', '/v1/projects'): USER,
    ('POST', '/v1/projects/package'): USER,
    ('GET', '/v1/projects/{project_id}'): P('project'),
    ('PATCH', '/v1/projects/{project_id}'): P('project', 'owner'),
    ('DELETE', '/v1/projects/{project_id}'): P('project', 'owner'),
    ('GET', '/v1/projects/{project_id}/package'): P('project', 'owner'),
    ('GET', '/v1/projects/{project_id}/members'): P('project'),
    ('POST', '/v1/projects/{project_id}/members'): P('project', 'owner'),
    ('PATCH', '/v1/projects/{project_id}/members/{user_id}'): P('project', 'owner'),
    ('DELETE', '/v1/projects/{project_id}/members/{user_id}'): P('project'),    # owner, or a member leaving
    ('GET', '/v1/projects/{project_id}/analyses'): P('project'),
    ('POST', '/v1/projects/{project_id}/analyses'): P('project', 'editor'),
    ('GET', '/v1/projects/{project_id}/jobs'): P('project'),
    ('POST', '/v1/projects/{project_id}/jobs'): P('project', 'editor'),
    ('GET', '/v1/projects/{project_id}/datasets'): P('project'),
    ('POST', '/v1/projects/{project_id}/datasets'): P('project', 'editor'),
    ('POST', '/v1/projects/{project_id}/datasets/mavedb'): P('project', 'editor'),
    ('GET', '/v1/projects/{project_id}/model-comparisons'): P('project'),
    ('GET', '/v1/projects/{project_id}/agreement'): P('project'),
    # analyses
    ('POST', '/v1/analyses/compare'): SELF,                         # both ids are in the body: checked there
    ('GET', '/v1/analyses/{analysis_id}'): P('analysis'),
    ('DELETE', '/v1/analyses/{analysis_id}'): P('analysis', 'owner'),
    ('GET', '/v1/analyses/{analysis_id}/report'): P('analysis'),
    ('GET', '/v1/analyses/{analysis_id}/export'): P('analysis'),
    ('GET', '/v1/analyses/{analysis_id}/suggestions'): P('analysis'),
    ('GET', '/v1/analyses/{analysis_id}/comparisons'): P('analysis'),
    ('POST', '/v1/analyses/{analysis_id}/comparisons'): P('analysis', 'editor'),
    ('GET', '/v1/comparisons/{comparison_id}'): P('comparison'),
    ('GET', '/v1/model-comparisons/{comparison_id}'): P('model_comparison'),
    ('GET', '/v1/model-comparisons/{comparison_id}/export'): P('model_comparison'),
    # jobs
    ('GET', '/v1/jobs/{job_id}'): P('job'),
    ('GET', '/v1/jobs/{job_id}/items'): P('job'),
    ('GET', '/v1/jobs/{job_id}/footprint'): P('job'),
    ('GET', '/v1/jobs/{job_id}/export'): P('job'),
    ('POST', '/v1/jobs/{job_id}/cancel'): P('job', 'editor'),
    # datasets
    ('GET', '/v1/datasets/{dataset_id}'): P('dataset'),
    ('POST', '/v1/datasets/{dataset_id}'): P('dataset', 'editor'),
    ('DELETE', '/v1/datasets/{dataset_id}'): P('dataset', 'owner'),
}

# resource -> (model, id column, its project column, the code and message a missing id already gets)
RESOURCES = {
    'project': (Project, Project.project_id, Project.project_id, 'PROJECT_NOT_FOUND', 'No project has this id.'),
    'analysis': (AnalysisRun, AnalysisRun.analysis_id, AnalysisRun.project_id, 'ANALYSIS_NOT_FOUND',
                 'No saved analysis has this id.'),
    'job': (AnalysisJob, AnalysisJob.job_id, AnalysisJob.project_id, 'JOB_NOT_FOUND', 'No job has this id.'),
    'dataset': (ImportDataset, ImportDataset.dataset_id, ImportDataset.project_id, 'DATASET_NOT_FOUND',
                'No dataset has this id.'),
    'comparison': (Comparison, Comparison.comparison_id, Comparison.project_id, 'COMPARISON_NOT_FOUND',
                   'No comparison has this id.'),
    'model_comparison': (ModelComparison, ModelComparison.comparison_id, ModelComparison.project_id,
                         'COMPARISON_NOT_FOUND', 'No model comparison has this id.'),
}


@dataclass(frozen=True)
class Grant:
    project_id: str
    owner_id: str | None
    role: str                           # owner | editor | viewer | local_operator


def accounts(request: Request) -> bool:
    return request.app.state.core.settings.auth_mode == 'accounts'


def demo_tiles(request: Request) -> set[tuple[str, int]]:
    out = set()
    for item in request.app.state.core.settings.demo_tiles:
        acc, _, n = item.partition(':')
        if acc and n.isdigit():
            out.add((acc.strip().upper(), int(n)))
    return out


def resolve(s, resource: str, rid: str, user_id: str | None, role: str = 'viewer') -> Grant:
    """The caller's grant on the project holding `rid`, decided in one statement; or the missing-id 404."""
    model, idcol, pcol, code, message = RESOURCES[resource]
    member = and_(ProjectMember.project_id == Project.project_id, ProjectMember.user_id == user_id,
                  ProjectMember.state == 'active')
    stmt = select(Project.project_id, Project.owner_id, ProjectMember.role)
    stmt = stmt.select_from(Project) if model is Project else (
        stmt.select_from(model).join(Project, Project.project_id == pcol))
    row = s.execute(stmt.outerjoin(ProjectMember, member)
                    .where(idcol == rid, or_(Project.owner_id == user_id, ProjectMember.user_id.is_not(None)))).first()
    if row is None:
        raise DomainError(code, message, 404)
    pid, owner, member_role = row
    have = 'owner' if owner == user_id else member_role
    if ROLE_RANK[have] < ROLE_RANK[role]:
        raise DomainError('FORBIDDEN', f'Your role in this project ({have}) does not allow this.', 403)
    return Grant(pid, owner, have)


def grant(request: Request, resource: str, rid: str, role: str = 'viewer') -> Grant:
    """For a handler that names a resource the path does not (a body field): same check as `enforce`."""
    if not accounts(request):
        return Grant('', None, 'local_operator')
    p = auth.require_user(request)
    with request.app.state.core.factory() as s:
        return resolve(s, resource, rid, p.user_id, role)


def principal(request: Request) -> auth.Principal | None:
    return auth.principal(request)


def caller_id(request: Request) -> str | None:
    """The signed-in account in `accounts`, None in the local mode."""
    p = auth.principal(request)
    return p.user_id if p is not None and p.mode == 'accounts' else None


def enforce(request: Request) -> None:
    """The application-wide dependency: apply the route's rule (FR-80)."""
    if not accounts(request):
        return
    route = request.scope.get('route')
    path = getattr(route, 'path', None)
    rule = RULES.get((request.method, path)) if path else None
    if rule is None:
        if request.method == 'HEAD' and path is not None:
            rule = RULES.get(('GET', path))
        if rule is None:
            raise DomainError('INTERNAL_ERROR', 'This route has no access rule.', 500)
    if rule.kind in ('public', 'self', 'guest_predict'):
        return
    if rule.kind == 'off':
        raise StarletteHTTPException(404)
    p = auth.principal(request)
    if rule.kind == 'guest_ref':
        if p is None and not _sample(request):
            raise DomainError('AUTH_REQUIRED', 'Sign in to read reference data beyond the sample tiles.', 401)
        return
    if p is None:
        raise DomainError('AUTH_REQUIRED', 'Sign in to continue.', 401)
    if rule.kind == 'user':
        return
    if rule.kind == 'admin':
        auth.require_admin(request)
        return
    assert rule.resource and rule.param
    rid = ws.parse_id(str(request.path_params.get(rule.param, '')), rule.param)
    with request.app.state.core.factory() as s:
        g = resolve(s, rule.resource, rid, p.user_id, rule.role)
    request.scope.setdefault('state', {})['grant'] = g


def _sample(request: Request) -> bool:
    params = request.path_params
    acc = str(params.get('uniprot_id', '')).upper()
    tiles = demo_tiles(request)
    if 'tile_index' in params:
        try:
            return (acc, int(params['tile_index'])) in tiles
        except (TypeError, ValueError):
            return False
    return any(a == acc for a, _ in tiles)


def check_guest_predict(request: Request, uniprot_id: str | None, tile_index: int | None, sequence: str | None,
                        model_id: str | None, override_domain: bool) -> None:
    """FR-84: without an account, only a bundled sample tile with the serving model and no override."""
    if not accounts(request) or auth.principal(request) is not None:
        return
    # The body is not validated yet here: a wrongly typed field (a list for the accession) must be refused as a
    # guest request, not crash the access check with a 500 (found by the contract fuzzing, 6 Dec 2026).
    ok = (sequence is None and isinstance(uniprot_id, str) and isinstance(tile_index, int) and model_id is None
          and not override_domain and (uniprot_id.upper(), int(tile_index)) in demo_tiles(request))
    if not ok:
        raise DomainError('AUTH_REQUIRED', 'Without an account only the sample tiles can be scored. Sign in to score '
                          'other tiles or a typed sequence.', 401)


def iter_routes(routes) -> list[tuple[str, str]]:
    """(method, path) of every API route, looking inside included routers: FastAPI 0.159 wraps each
    `include_router` in an object of its own, so `app.routes` is not flat."""
    from fastapi.routing import APIRoute
    out: set[tuple[str, str]] = set()
    for r in routes:
        if isinstance(r, APIRoute):
            out.update((m, r.path) for m in (r.methods or ()) if m != "HEAD")
        inner = getattr(r, 'original_router', None)
        if inner is not None:
            out.update(iter_routes(inner.routes))
    return sorted(out)


def check_rules(app) -> None:
    """At start-up, in both modes: a route without an access rule stops the application (FR-80)."""
    missing = [rt for rt in iter_routes(app.routes) if rt not in RULES]
    if missing:
        raise RuntimeError(f'routes without an access rule in api/access.py: {missing}')


def current_grant(request: Request) -> Grant | None:
    return (request.scope.get('state') or {}).get('grant')
