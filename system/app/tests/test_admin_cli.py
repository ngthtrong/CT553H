"""`python -m api.admin_cli assign-owner` (D-S1 `public` profile, db-design §10j): when an installation moves to
`DF_AUTH_MODE=accounts`, every project without an owner goes to one active administrator. Runs on both backends."""
from __future__ import annotations

import io
import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from api.admin_cli import main
from db.models import AppUser, AuditLog, Project
from db.session import make_engine, make_session_factory

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


@pytest.fixture()
def db(dbcopy):
    eng = make_engine(dbcopy)
    s = make_session_factory(eng)()
    admin, researcher, locked = (str(uuid.uuid4()) for _ in range(3))
    s.add_all([
        AppUser(user_id=admin, email='admin@example.org', display_name='a', password_hash='h', role='admin',
                state='active', created_at=NOW),
        AppUser(user_id=researcher, email='r@example.org', display_name='r', password_hash='h', state='active',
                created_at=NOW),
        AppUser(user_id=locked, email='locked@example.org', display_name='l', password_hash='h', role='admin',
                state='locked', created_at=NOW),
    ])
    s.flush()
    local = [str(uuid.uuid4()) for _ in range(3)]
    for i, pid in enumerate(local):
        s.add(Project(project_id=pid, name=f'Local project {i}', created_at=NOW, updated_at=NOW))
    owned = str(uuid.uuid4())
    s.add(Project(project_id=owned, name='Already owned', owner_id=researcher, created_at=NOW, updated_at=NOW))
    s.commit()
    s.close()
    eng.dispose()
    yield {'url': dbcopy, 'admin': admin, 'researcher': researcher, 'local': local, 'owned': owned}


def owners(url) -> dict[str, str | None]:
    eng = make_engine(url)
    try:
        with make_session_factory(eng)() as s:
            return dict(s.execute(select(Project.project_id, Project.owner_id)).all())
    finally:
        eng.dispose()


def audit_count(url) -> int:
    eng = make_engine(url)
    try:
        with make_session_factory(eng)() as s:
            return s.scalar(select(func.count()).select_from(AuditLog).where(AuditLog.action == 'projects_assigned'))
    finally:
        eng.dispose()


def run(url, *args) -> tuple[int, str]:
    out = io.StringIO()
    return main(['--database-url', url, 'assign-owner', *args], out=out), out.getvalue()


def test_dry_run_reports_and_writes_nothing(db):
    before = owners(db['url'])
    code, text = run(db['url'], '--email', 'ADMIN@example.org ', '--dry-run')
    assert code == 0 and text.startswith('would assign 3 project(s)') and db['admin'] in text
    assert owners(db['url']) == before and audit_count(db['url']) == 0
    assert 'Local project' not in text and 'admin@example.org' not in text          # counts and ids only


def test_assigns_only_projects_without_owner_and_is_audited(db):
    code, text = run(db['url'], '--email', 'admin@example.org')
    assert code == 0 and text.startswith('assigned 3 project(s)')
    got = owners(db['url'])
    assert all(got[p] == db['admin'] for p in db['local'])
    assert got[db['owned']] == db['researcher']                                    # an owned project is left alone
    assert audit_count(db['url']) == 1
    code, text = run(db['url'], '--email', 'admin@example.org')                     # nothing left: no second entry
    assert code == 0 and text.startswith('assigned 0') and audit_count(db['url']) == 1


@pytest.mark.parametrize('email', ['nobody@example.org', 'r@example.org', 'locked@example.org'])
def test_refuses_anything_but_an_active_administrator(db, email, capsys):
    before = owners(db['url'])
    code, _ = run(db['url'], '--email', email)
    assert code == 2 and 'error:' in capsys.readouterr().err
    assert owners(db['url']) == before and audit_count(db['url']) == 0
