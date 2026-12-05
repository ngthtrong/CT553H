"""WP2 of the implementation plan: workspace tables (migration 0002), borderline domain states (0003) and workspace
paths. Test IDs from system/test-plan.md where one applies (HIST-03, SEC-02, DEP-01); the rest check db-design §11
invariants directly."""
from __future__ import annotations

import os
import shutil
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import event, select, text
from sqlalchemy.exc import IntegrityError

from api import workspace_store as wstore
from api.workspace import WorkspacePathError, dataset_relpath, project_dir, remove_project_dir, resolve_stored
from db.models import (
    AnalysisCell,
    AnalysisJob,
    AnalysisRun,
    Comparison,
    ImportDataset,
    ImportObservation,
    JobItem,
    ModelVersion,
    Project,
)
from db.session import make_engine, make_session_factory

APP = Path(__file__).resolve().parents[1]
REFERENCE = ('protein', 'tile', 'measured_cell', 'clinvar_variant', 'model_version', 'data_source')
WORKSPACE = ('project', 'analysis_job', 'job_item', 'analysis_run', 'analysis_cell', 'import_dataset',
             'import_observation', 'comparison')
SEQ = 'MKTAYIAKQRQISFVKSHFSRQLEERLG'
NOW = datetime(2026, 11, 16, 12, 0, tzinfo=UTC)


def alembic_cfg(url: str) -> Config:
    cfg = Config(str(APP / 'backend/alembic.ini'))
    cfg.set_main_option('sqlalchemy.url', url)
    return cfg


def counts(url: str, tables) -> dict[str, int]:
    with make_engine(url).connect() as c:
        return {t: c.execute(text(f'SELECT count(*) FROM {t}')).scalar_one() for t in tables}


def uid() -> str:
    return str(uuid.uuid4())


@pytest.fixture()
def ws(dbcopy):
    """A session on a private copy of the miniature database at head, plus the effect model id."""
    eng = make_engine(dbcopy)
    session = make_session_factory(eng)()
    model_id = session.scalars(select(ModelVersion.model_id).where(ModelVersion.role == 'effect')).first()
    yield session, model_id, dbcopy
    session.close()
    eng.dispose()


def add_project(s, name='p') -> str:
    pid = uid()
    s.add(Project(project_id=pid, name=name, created_at=NOW, updated_at=NOW))
    s.flush()
    return pid


def add_job(s, pid, model_id) -> str:
    jid = uid()
    s.add(AnalysisJob(job_id=jid, project_id=pid, mode='peptides', total=1, input_snapshot={}, configuration_snapshot={},
                      model_id=model_id, model_sha256='0' * 64, calibrator='platt', created_at=NOW, updated_at=NOW))
    s.add(JobItem(job_id=jid, item_id='i1', ordinal=1, input_id='pep-1', sequence=SEQ, updated_at=NOW))
    s.flush()
    return jid


def run_row(pid, model_id, **kw) -> AnalysisRun:
    base = dict(analysis_id=uid(), project_id=pid, model_id=model_id, input_kind='sequence', input_sequence=SEQ,
                domain_status='unknown', result={}, provenance={}, annotation_snapshot={}, created_at=NOW)
    base.update(kw)
    return AnalysisRun(**base)


def dataset_row(pid, **kw) -> ImportDataset:
    did = kw.pop('dataset_id', uid())
    base = dict(dataset_id=did, project_id=pid, name='screen', revision=1, state='staged',
                file_path=dataset_relpath(pid, did, '.csv'), sha256='a' * 64, assay='GPS', endpoint='delta_psi',
                units='PSI', source='lab', reference_description='ref', compatibility='zhang_gps_dpsi',
                committable=True, counts={}, validation_report=[], created_at=NOW, expires_at=NOW + timedelta(hours=24))
    base.update(kw)
    return ImportDataset(**base)


# --- migration ----------------------------------------------------------------------------------------------------

def test_head_has_all_workspace_tables(mini_db):
    assert counts(mini_db['url'], WORKSPACE) == dict.fromkeys(WORKSPACE, 0)
    with make_engine(mini_db['url']).connect() as c:
        assert c.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0013'


@pytest.mark.sqlite_only
def test_workspace_migrations_keep_reference_rows_and_downgrade(dbcopy):
    """Up/down of 0002/0003 on a loaded database leaves every reference table with the same rows (WP2.5)."""
    before = counts(dbcopy, REFERENCE)
    command.downgrade(alembic_cfg(dbcopy), '0001')
    assert counts(dbcopy, REFERENCE) == before
    with make_engine(dbcopy).connect() as c:
        names = {r[0] for r in c.exec_driver_sql("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert not names & set(WORKSPACE)
    command.upgrade(alembic_cfg(dbcopy), 'head')
    assert counts(dbcopy, REFERENCE) == before
    with sqlite3.connect(dbcopy.removeprefix('sqlite:///')) as c:
        assert c.execute('PRAGMA foreign_key_check').fetchall() == []
        assert c.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'


def test_borderline_states_accepted_and_downgrade_refuses_to_drop_them(dbcopy):
    eng = make_engine(dbcopy)
    with eng.begin() as c:
        tile_id = c.execute(text("SELECT tile_id FROM tile WHERE domain_status = 'measured_in_domain' LIMIT 1")).scalar()
        assert tile_id is not None
        c.execute(text("UPDATE tile SET domain_status = 'measured_borderline' WHERE tile_id = :t"), {'t': tile_id})
    with pytest.raises(RuntimeError, match='borderline'):
        command.downgrade(alembic_cfg(dbcopy), '0002')
    with eng.begin() as c:
        c.execute(text("UPDATE tile SET domain_status = 'measured_in_domain' WHERE tile_id = :t"), {'t': tile_id})
    command.downgrade(alembic_cfg(dbcopy), '0002')
    with eng.begin() as c, pytest.raises(IntegrityError):
        c.execute(text("UPDATE tile SET domain_status = 'measured_borderline' WHERE tile_id = :t"), {'t': tile_id})
    eng.dispose()


@pytest.mark.sqlite_only
def test_rebuild_refuses_with_foreign_keys_on(dbcopy):
    """The SQLite rebuild of `tile` would cascade into measured_cell if foreign keys were on; the migration refuses."""
    eng = make_engine(dbcopy)                    # the application engine switches foreign keys on
    cfg = alembic_cfg(dbcopy)
    with eng.begin() as conn:
        cfg.attributes['connection'] = conn
        with pytest.raises(RuntimeError, match='foreign_keys'):
            command.downgrade(cfg, '0002')
    eng.dispose()
    assert counts(dbcopy, ('measured_cell',))['measured_cell'] > 0


DEV_BACKUP = APP / '.data/backup/dev-2026-11-16.db'


@pytest.mark.slow
@pytest.mark.sqlite_only
@pytest.mark.skipif(not DEV_BACKUP.exists(), reason='dev.db backup not present')
def test_migrations_on_copy_of_dev_db(tmp_path):
    """WP2 acceptance on the real 453 MB database: the backup is copied, never migrated in place."""
    path = tmp_path / 'dev.db'
    shutil.copy(DEV_BACKUP, path)
    path.chmod(0o600)
    url = f'sqlite:///{path}'
    before = counts(url, REFERENCE)
    command.upgrade(alembic_cfg(url), 'head')
    assert counts(url, REFERENCE) == before
    assert counts(url, WORKSPACE) == dict.fromkeys(WORKSPACE, 0)
    command.downgrade(alembic_cfg(url), '0001')
    assert counts(url, REFERENCE) == before


PG_URL = os.environ.get('DF_TEST_PG_URL')


@pytest.mark.skipif(not PG_URL, reason='DF_TEST_PG_URL not set (local PostgreSQL 16 integration)')
def test_migrations_on_postgres():
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from db.models import Base
    cfg = alembic_cfg(PG_URL)
    command.downgrade(cfg, 'base')
    command.upgrade(cfg, 'head')
    eng = make_engine(PG_URL)
    with eng.connect() as conn:
        assert compare_metadata(MigrationContext.configure(conn), Base.metadata) == []
    command.downgrade(cfg, 'base')
    command.upgrade(cfg, 'head')
    eng.dispose()


# --- db-design §11 invariants -------------------------------------------------------------------------------------

def test_run_cannot_point_at_another_projects_job(ws):
    s, model_id, _ = ws
    a, b = add_project(s, 'a'), add_project(s, 'b')
    job = add_job(s, a, model_id)
    s.add(run_row(b, model_id, job_id=job, item_id='i1'))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()


def test_comparison_cannot_cross_projects(ws):
    s, model_id, _ = ws
    a, b = add_project(s, 'a'), add_project(s, 'b')
    run = run_row(a, model_id)
    ds = dataset_row(b)
    s.add_all([run, ds])
    s.flush()
    s.add(Comparison(comparison_id=uid(), project_id=a, analysis_id=run.analysis_id, dataset_id=ds.dataset_id,
                     aggregation='mean', compatible=True, matched=0, counts={}, rows=[], provenance={},
                     created_at=NOW))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()


def test_one_run_per_job_item(ws):
    s, model_id, _ = ws
    pid = add_project(s)
    job = add_job(s, pid, model_id)
    s.add(run_row(pid, model_id, job_id=job, item_id='i1'))
    s.flush()
    s.add(run_row(pid, model_id, job_id=job, item_id='i1'))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()


@pytest.mark.parametrize('fields', [
    {'state': 'running'},                                            # a running item must hold a lease
    {'tile_index': 2, 'start_pos': 23, 'end_pos': 50},               # start must be (n-1)*23+1 = 24
    {'domain_status': 'borderline'},                                 # only the two qualified borderline states exist
])
def test_job_item_constraints(ws, fields):
    s, model_id, _ = ws
    pid = add_project(s)
    jid = add_job(s, pid, model_id)
    s.add(JobItem(job_id=jid, item_id='i2', ordinal=2, input_id='x', updated_at=NOW, **fields))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()


@pytest.mark.parametrize('value, reason', [(None, None), (1.5, 'below detection')])
def test_observation_needs_value_or_reason_not_both(ws, value, reason):
    s, _, _ = ws
    pid = add_project(s)
    ds = dataset_row(pid)
    s.add(ds)
    s.flush()
    s.add(ImportObservation(observation_id=uid(), dataset_id=ds.dataset_id, row_number=1, peptide_id='p', wt_sequence=SEQ,
                            position=1, wt_aa='M', mut_aa='A', replicate_id='r1', observed_value=value,
                            missing_reason=reason))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()


def test_new_file_is_new_revision_not_overwrite(ws):
    s, _, _ = ws
    pid = add_project(s)
    s.add(dataset_row(pid, revision=1))
    s.commit()
    s.add(dataset_row(pid, revision=1))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()
    s.add(dataset_row(pid, revision=2))
    s.flush()


def test_project_delete_cascades_owned_rows_only(ws):
    """HIST-03 (database part): deleting a project removes its rows and nothing else."""
    s, model_id, url = ws
    keep, gone = add_project(s, 'keep'), add_project(s, 'gone')
    for pid in (keep, gone):
        job = add_job(s, pid, model_id)
        run = run_row(pid, model_id, job_id=job, item_id='i1')
        ds = dataset_row(pid, state='committed', committed_at=NOW, expires_at=None)
        s.add_all([run, ds])
        s.flush()
        s.add(AnalysisCell(analysis_id=run.analysis_id, position=1, mut_aa='A', wt_aa='M', score_raw=0.1,
                           prob_calibrated=0.2, rank_in_tile=1, top10=True))
        s.add(ImportObservation(observation_id=uid(), dataset_id=ds.dataset_id, row_number=1, peptide_id='p',
                                wt_sequence=SEQ, position=1, wt_aa='M', mut_aa='A', replicate_id='r1',
                                observed_value=0.5))
        s.add(Comparison(comparison_id=uid(), project_id=pid, analysis_id=run.analysis_id, dataset_id=ds.dataset_id,
                         replicate_id='r1', compatible=True, matched=1, counts={}, rows=[], provenance={},
                         created_at=NOW))
    s.commit()
    reference = counts(url, REFERENCE)
    s.delete(s.get(Project, gone))
    s.commit()
    after = counts(url, WORKSPACE)
    assert after == {'project': 1, 'analysis_job': 1, 'job_item': 1, 'analysis_run': 1, 'analysis_cell': 1,
                     'import_dataset': 1, 'import_observation': 1, 'comparison': 1}
    assert counts(url, REFERENCE) == reference
    assert s.get(Project, keep) is not None


# --- workspace paths (SEC-02, NFR-08) -----------------------------------------------------------------------------

@pytest.mark.parametrize('bad', ['../etc', '..', '', 'A' * 36, '{12345678-1234-1234-1234-123456789abc}',
                                 '12345678-1234-1234-1234-123456789ABC', '/tmp/x', 'urn:uuid:12345678-1234-1234-1234-123456789abc'])
def test_project_dir_rejects_anything_but_canonical_uuid(tmp_path, bad):
    with pytest.raises(WorkspacePathError):
        project_dir(tmp_path, bad)


def test_paths_are_generated_and_stay_inside_root(tmp_path):
    pid, did = uid(), uid()
    rel = dataset_relpath(pid, did, '.tsv')
    assert rel == f'{pid}/{did}.tsv'
    assert resolve_stored(tmp_path, rel) == (tmp_path / rel).resolve()
    with pytest.raises(WorkspacePathError):
        dataset_relpath(pid, did, '.xlsx')
    for stored in (f'{pid}/../{did}.csv', f'/{pid}/{did}.csv', f'{pid}/{did}.csv/..', 'evil.csv'):
        with pytest.raises(WorkspacePathError):
            resolve_stored(tmp_path, stored)


def test_symlink_out_of_root_is_refused(tmp_path):
    root, outside = tmp_path / 'ws', tmp_path / 'outside'
    root.mkdir()
    outside.mkdir()
    pid = uid()
    (root / pid).symlink_to(outside, target_is_directory=True)
    with pytest.raises(WorkspacePathError):
        project_dir(root, pid)


def test_remove_project_dir_reports_failure_for_retry(tmp_path, monkeypatch):
    pid = uid()
    d = tmp_path / pid
    d.mkdir()
    (d / 'x.csv').write_text('a')
    assert remove_project_dir(tmp_path, uid()) is None          # never created: nothing to do

    def boom(*_a, **_k):
        raise PermissionError(13, 'Permission denied')
    monkeypatch.setattr('api.workspace.shutil.rmtree', boom)
    assert 'PermissionError' in remove_project_dir(tmp_path, pid)
    assert d.exists()
    monkeypatch.undo()
    assert remove_project_dir(tmp_path, pid) is None
    assert not d.exists()


def test_migration_0005_adds_nullable_columns_up_and_down(dbcopy):
    """plan-system 1.3/1.7: seed-spread columns on both cell tables and job_item.duration_ms; down removes them and
    keeps every row (runs on SQLite and PostgreSQL, R-5)."""
    from sqlalchemy import inspect

    def cols(table):
        eng = make_engine(dbcopy)
        try:
            return {c['name'] for c in inspect(eng).get_columns(table)}
        finally:
            eng.dispose()

    seed = {'score_seed_sd', 'score_seed_min', 'score_seed_max'}
    assert seed <= cols('analysis_cell') and seed <= cols('prediction_cell') and 'duration_ms' in cols('job_item')
    before = counts(dbcopy, REFERENCE)
    command.downgrade(alembic_cfg(dbcopy), '0004')
    assert not seed & cols('analysis_cell') and not seed & cols('prediction_cell')
    assert 'duration_ms' not in cols('job_item')
    assert counts(dbcopy, REFERENCE) == before
    command.upgrade(alembic_cfg(dbcopy), 'head')
    assert seed <= cols('analysis_cell') and 'duration_ms' in cols('job_item')
    assert counts(dbcopy, REFERENCE) == before


def test_migration_0006_model_comparison_up_and_down(dbcopy):
    """plan-system 2.2: the model_comparison table; down removes it, reference rows untouched (R-5)."""
    from sqlalchemy import inspect

    def tables():
        eng = make_engine(dbcopy)
        try:
            return set(inspect(eng).get_table_names())
        finally:
            eng.dispose()

    assert 'model_comparison' in tables()
    before = counts(dbcopy, REFERENCE)
    command.downgrade(alembic_cfg(dbcopy), '0005')
    assert 'model_comparison' not in tables() and counts(dbcopy, REFERENCE) == before
    command.upgrade(alembic_cfg(dbcopy), 'head')
    assert 'model_comparison' in tables()


def test_migration_0007_worker_heartbeat_up_and_down(dbcopy):
    """plan-system 4.2: worker_heartbeat; down removes it (R-5)."""
    from sqlalchemy import inspect
    eng = make_engine(dbcopy)
    assert 'worker_heartbeat' in inspect(eng).get_table_names()
    eng.dispose()
    command.downgrade(alembic_cfg(dbcopy), '0006')
    eng = make_engine(dbcopy)
    assert 'worker_heartbeat' not in inspect(eng).get_table_names()
    eng.dispose()
    command.upgrade(alembic_cfg(dbcopy), 'head')


def test_migration_0011_insertion_order_up_and_down(dbcopy):
    """0011: analysis_job.seq and analysis_run.seq, with the per-project listing indexes on `seq`. Down removes both
    columns and restores the created_at indexes; a re-upgrade backfills 1..N in created_at order (R-5)."""
    from sqlalchemy import inspect

    def schema(table) -> tuple[set[str], set[tuple[str, ...]]]:
        eng = make_engine(dbcopy)
        try:
            ins = inspect(eng)
            cols = {c['name'] for c in ins.get_columns(table)}
            idx = {tuple(i['column_names']) for i in ins.get_indexes(table)}
            return cols, idx
        finally:
            eng.dispose()

    tables = (('analysis_job', 'job_id'), ('analysis_run', 'analysis_id'))
    eng = make_engine(dbcopy)
    session = make_session_factory(eng)()
    pid = add_project(session)
    model_id = session.scalars(select(ModelVersion.model_id).where(ModelVersion.role == 'effect')).first()
    jobs = []
    for i in range(3):                       # distinct created_at: the backfill orders by it, not by the random id
        jid = add_job(session, pid, model_id)
        session.get(AnalysisJob, jid).created_at = NOW + timedelta(minutes=i)
        jobs.append(jid)
    runs = [run_row(pid, model_id, created_at=NOW + timedelta(minutes=i)) for i in range(3)]
    for r in runs:
        session.add(r)
    session.commit()
    order = {'analysis_job': jobs, 'analysis_run': [r.analysis_id for r in runs]}
    session.close()
    eng.dispose()

    for table, pk in tables:
        cols, idx = schema(table)
        assert 'seq' in cols and ('project_id', 'seq', pk) in idx
    before = counts(dbcopy, REFERENCE)
    command.downgrade(alembic_cfg(dbcopy), '0010')
    for table, pk in tables:
        cols, idx = schema(table)
        assert 'seq' not in cols and ('project_id', 'created_at', pk) in idx
    assert counts(dbcopy, REFERENCE) == before
    command.upgrade(alembic_cfg(dbcopy), 'head')

    eng = make_engine(dbcopy)
    with eng.connect() as conn:
        for table, pk in tables:
            got = conn.execute(text(f'SELECT {pk}, seq FROM {table} ORDER BY seq')).all()
            assert [row[1] for row in got] == list(range(1, len(got) + 1))           # 1..N, strictly increasing
            # the three rows this test added keep their created_at order (the mini database adds no others)
            assert [str(row[0]) for row in got if str(row[0]) in order[table]] == order[table]
    eng.dispose()
    assert counts(dbcopy, REFERENCE) == before


def test_migration_0013_insertion_order_of_datasets_and_comparisons_up_and_down(dbcopy):
    """0013: import_dataset.seq, comparison.seq and model_comparison.seq; the comparison and model-comparison listing
    indexes move to `seq`. Down removes the columns and restores the created_at indexes; a re-upgrade backfills 1..N
    in created_at order, the id breaking ties (R-5)."""
    from sqlalchemy import inspect

    from db.models import ModelComparison

    def schema(table) -> tuple[set[str], set[tuple[str, ...]]]:
        eng = make_engine(dbcopy)
        try:
            ins = inspect(eng)
            return {c['name'] for c in ins.get_columns(table)}, {tuple(i['column_names']) for i in ins.get_indexes(table)}
        finally:
            eng.dispose()

    eng = make_engine(dbcopy)
    session = make_session_factory(eng)()
    pid = add_project(session)
    model_id = session.scalars(select(ModelVersion.model_id).where(ModelVersion.role == 'effect')).first()
    runs = [run_row(pid, model_id) for _ in range(2)]
    session.add_all(runs)
    session.flush()
    # inserted newest first, so the backfill must follow created_at and not the insertion it cannot see
    stamps = [NOW + timedelta(minutes=m) for m in (2, 1, 0)]
    datasets = [dataset_row(pid, name=f'd{i}', state='committed', committed_at=t, expires_at=None, created_at=t)
                for i, t in enumerate(stamps)]
    session.add_all(datasets)
    session.flush()
    comps = [Comparison(comparison_id=uid(), project_id=pid, analysis_id=runs[0].analysis_id, dataset_id=d.dataset_id,
                        aggregation='mean', compatible=True, matched=1, counts={}, rows=[], provenance={}, created_at=t)
             for d, t in zip(datasets, stamps, strict=True)]
    models = [ModelComparison(comparison_id=uid(), project_id=pid, analysis_a=runs[0].analysis_id,
                              analysis_b=runs[1].analysis_id, sequence_sha256='0' * 64, metrics={}, disagreements=[],
                              provenance={}, created_at=t) for t in stamps]
    session.add_all(comps + models)
    session.commit()
    order = {'import_dataset': [d.dataset_id for d in datasets][::-1], 'comparison': [x.comparison_id for x in comps][::-1],
             'model_comparison': [x.comparison_id for x in models][::-1]}
    session.close()
    eng.dispose()

    tables = (('import_dataset', 'dataset_id', None), ('comparison', 'comparison_id', 'analysis_id'),
              ('model_comparison', 'comparison_id', 'project_id'))
    for table, pk, lead in tables:
        cols, idx = schema(table)
        assert 'seq' in cols
        if lead:
            assert (lead, 'seq', pk) in idx and (lead, 'created_at', pk) not in idx
    before = counts(dbcopy, REFERENCE + ('import_dataset', 'comparison', 'model_comparison'))
    command.downgrade(alembic_cfg(dbcopy), '-1')
    for table, pk, lead in tables:
        cols, idx = schema(table)
        assert 'seq' not in cols
        if lead:
            assert (lead, 'created_at', pk) in idx and (lead, 'seq', pk) not in idx
    assert counts(dbcopy, REFERENCE + ('import_dataset', 'comparison', 'model_comparison')) == before
    command.upgrade(alembic_cfg(dbcopy), 'head')

    eng = make_engine(dbcopy)
    with eng.connect() as conn:
        assert conn.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0013'
        for table, pk, _lead in tables:
            got = conn.execute(text(f'SELECT {pk}, seq FROM {table} ORDER BY seq')).all()
            assert [row[1] for row in got] == list(range(1, len(got) + 1))           # 1..N, strictly increasing
            assert [str(row[0]) for row in got if str(row[0]) in order[table]] == order[table]
    eng.dispose()
    assert counts(dbcopy, REFERENCE + ('import_dataset', 'comparison', 'model_comparison')) == before


def test_migration_0008_job_priority_up_and_down(dbcopy):
    """plan-system 4.5: analysis_job.priority (default 0); down removes it (R-5)."""
    from sqlalchemy import inspect

    def cols():
        eng = make_engine(dbcopy)
        try:
            return {c['name'] for c in inspect(eng).get_columns('analysis_job')}
        finally:
            eng.dispose()
    assert 'priority' in cols()
    command.downgrade(alembic_cfg(dbcopy), '0007')
    assert 'priority' not in cols()
    command.upgrade(alembic_cfg(dbcopy), 'head')
    assert 'priority' in cols()


# --- migration 0012: accounts and access (D-S1 `public` profile, plan-system 9.4) ----------------------------------

ACCOUNT_TABLES = ('app_user', 'user_session', 'email_token', 'email_outbox', 'audit_log', 'user_quota',
                  'app_setting', 'project_member')


def _schema(url: str, tables) -> dict:
    """Columns, indexes, foreign keys, unique and check constraints of `tables`, reflected, as comparable sets."""
    from sqlalchemy import inspect
    eng = make_engine(url)
    try:
        ins = inspect(eng)
        out = {}
        for t in tables:
            out[t] = {
                'columns': {(c['name'], str(c['type']), c['nullable']) for c in ins.get_columns(t)},
                'indexes': {(i['name'], tuple(i['column_names']), bool(i['unique'])) for i in ins.get_indexes(t)},
                'fks': {(f['name'], tuple(f['constrained_columns']), f['referred_table'],
                         (f.get('options') or {}).get('ondelete')) for f in ins.get_foreign_keys(t)},
                'uniques': {(u['name'], tuple(u['column_names'])) for u in ins.get_unique_constraints(t)},
                'checks': {c['name'] for c in ins.get_check_constraints(t)},
                'pk': tuple(ins.get_pk_constraint(t)['constrained_columns']),
            }
        return out
    finally:
        eng.dispose()


def test_migration_0012_accounts_up_and_down(dbcopy):
    """0012 adds the account tables, `project.owner_id` and `analysis_job.submitted_by` (db-design §10j). The
    constraints hold; deleting an account cascades to its own rows, never to a project it owns; down removes every
    account table and both columns and keeps every project, job and reference row (R-5, both backends)."""
    from sqlalchemy import inspect

    def tables() -> set[str]:
        eng = make_engine(dbcopy)
        try:
            return set(inspect(eng).get_table_names())
        finally:
            eng.dispose()

    def cols(table) -> set[str]:
        eng = make_engine(dbcopy)
        try:
            return {c['name'] for c in inspect(eng).get_columns(table)}
        finally:
            eng.dispose()

    assert set(ACCOUNT_TABLES) <= tables()
    assert 'owner_id' in cols('project') and 'submitted_by' in cols('analysis_job')

    eng = make_engine(dbcopy)                        # make_engine turns SQLite foreign keys on, as the app does
    s = make_session_factory(eng)()
    model_id = s.scalars(select(ModelVersion.model_id).where(ModelVersion.role == 'effect')).first()
    from db.models import AppSetting, AppUser, AuditLog, EmailOutbox, EmailToken, ProjectMember, UserQuota, UserSession
    owner, editor = uid(), uid()
    for u, mail in ((owner, 'owner@example.org'), (editor, 'editor@example.org')):
        s.add(AppUser(user_id=u, email=mail, display_name='x', password_hash='$argon2id$test', created_at=NOW))
    s.flush()
    local_pid = add_project(s, 'local')                              # owner_id stays null: the local profile
    pid = add_project(s, 'owned')
    s.get(Project, pid).owner_id = owner
    jid = add_job(s, pid, model_id)
    s.get(AnalysisJob, jid).submitted_by = editor
    s.add_all([
        ProjectMember(project_id=pid, user_id=editor, role='editor', state='active', invited_by=owner,
                      created_at=NOW, accepted_at=NOW),
        UserSession(session_id_hash='a' * 64, user_id=editor, created_at=NOW, expires_at=NOW + timedelta(days=30),
                    last_seen_at=NOW),
        EmailToken(token_hash='b' * 64, purpose='verify', user_id=editor, created_at=NOW,
                   expires_at=NOW + timedelta(days=1)),
        UserQuota(user_id=editor, max_projects=3, updated_at=NOW),
        EmailOutbox(message_id=uid(), to_address='editor@example.org', template='verify', body='link',
                    created_at=NOW),
        AuditLog(at=NOW, actor_id=editor, action='login', target_id=editor, detail={}),
        AppSetting(key='account_cap', value=50, updated_at=NOW),
    ])
    s.commit()

    def refused(obj) -> None:
        s.add(obj)
        with pytest.raises(IntegrityError):
            s.flush()
        s.rollback()

    refused(AppUser(user_id=uid(), email='owner@example.org', display_name='y', password_hash='h', created_at=NOW))
    refused(AppUser(user_id=uid(), email='z@example.org', display_name='y', password_hash='h', created_at=NOW,
                    role='root'))
    refused(ProjectMember(project_id=local_pid, user_id=editor, role='owner', created_at=NOW))   # owner is owner_id
    refused(ProjectMember(project_id=local_pid, user_id=editor, role='viewer', state='active', created_at=NOW))
    refused(EmailToken(token_hash='c' * 64, purpose='project_invite', user_id=editor, created_at=NOW,
                       expires_at=NOW + timedelta(days=1)))
    refused(UserQuota(user_id=owner, max_projects=-1, updated_at=NOW))

    # An account that still owns a project cannot be removed (no ON DELETE on owner_id, FR-77)...
    s.delete(s.get(AppUser, owner))
    with pytest.raises(IntegrityError):
        s.flush()
    s.rollback()
    # ...while removing a member cascades to its own rows and leaves the job with no submitter.
    s.delete(s.get(AppUser, editor))
    s.commit()
    assert s.scalar(select(ProjectMember).where(ProjectMember.user_id == editor)) is None
    assert s.get(UserSession, 'a' * 64) is None and s.get(EmailToken, 'b' * 64) is None
    assert s.get(UserQuota, editor) is None
    assert s.get(AnalysisJob, jid).submitted_by is None and s.get(Project, pid) is not None
    assert s.scalar(select(AuditLog.action).where(AuditLog.actor_id == editor)) == 'login'   # outlives the account
    s.close()
    eng.dispose()

    workspace_before = counts(dbcopy, WORKSPACE)
    before = counts(dbcopy, REFERENCE)
    command.downgrade(alembic_cfg(dbcopy), '0011')
    assert not set(ACCOUNT_TABLES) & tables()
    assert 'owner_id' not in cols('project') and 'submitted_by' not in cols('analysis_job')
    assert counts(dbcopy, WORKSPACE) == workspace_before and counts(dbcopy, REFERENCE) == before
    if dbcopy.startswith('sqlite:///'):
        with sqlite3.connect(dbcopy.removeprefix('sqlite:///')) as c:
            assert c.execute('PRAGMA foreign_key_check').fetchall() == []
    command.upgrade(alembic_cfg(dbcopy), 'head')
    assert set(ACCOUNT_TABLES) <= tables() and 'owner_id' in cols('project')
    assert counts(dbcopy, WORKSPACE) == workspace_before and counts(dbcopy, REFERENCE) == before


def test_migration_0012_down_restores_the_0011_schema(tmp_path):
    """On SQLite the downgrade rebuilds `project` and `analysis_job` (SQLite refuses DROP COLUMN on a foreign-key
    column); the rebuilt tables must equal what 0011 created — every column, index, foreign key, unique and check
    constraint — and every table that refers to them must keep its foreign keys. Same comparison on PostgreSQL."""
    from tests.conftest import BACKEND, fresh_db_url, pg_drop
    affected = ('project', 'analysis_job', 'job_item', 'analysis_run', 'import_dataset', 'comparison',
                'model_comparison')
    pristine, roundtrip = fresh_db_url(tmp_path, 'a.db'), fresh_db_url(tmp_path, 'b.db')
    try:
        command.upgrade(alembic_cfg(pristine), '0011')
        command.upgrade(alembic_cfg(roundtrip), 'head')
        command.downgrade(alembic_cfg(roundtrip), '0011')
        assert _schema(roundtrip, affected) == _schema(pristine, affected)
    finally:
        if BACKEND == 'postgresql':
            pg_drop(pristine)
            pg_drop(roundtrip)


def test_project_list_counts_a_page_in_three_statements_and_agrees_with_the_per_project_count(ws):
    """5 Dec 2026: a page of the project list made three statements per project (75 for 25 projects, about 100 ms
    whatever the number of projects). The grouped count must give the same numbers, 0 for a kind with no rows, and a
    page must cost three counting statements, not 3 x page size."""
    s, model_id, _ = ws
    ids = [add_project(s, f'p{i}') for i in range(12)]
    for i, pid in enumerate(ids):
        for _ in range(i % 4):
            s.add(run_row(pid, model_id))
        if i % 3 == 0:
            add_job(s, pid, model_id)
        if i % 5 == 0:
            s.add(dataset_row(pid))
    s.flush()
    assert wstore.project_counts_many(s, ids) == {pid: wstore.project_counts(s, pid) for pid in ids}
    assert wstore.project_counts_many(s, []) == {}

    statements: list[str] = []

    def spy(conn, cursor, statement, parameters, context, executemany):
        if 'count(' in statement.lower():
            statements.append(statement)
    engine = s.get_bind()
    event.listen(engine, 'before_cursor_execute', spy)
    try:
        page = wstore.list_projects(s, 0, 10)
    finally:
        event.remove(engine, 'before_cursor_execute', spy)
    assert len(page['items']) == 10
    # one statement for the total, three for the page; before the change: one + 3 x 10
    assert len(statements) == 4, statements
    for item in page['items']:
        assert item['counts'] == wstore.project_counts(s, item['project_id'])
