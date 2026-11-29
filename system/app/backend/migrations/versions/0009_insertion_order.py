"""analysis_job.seq, analysis_run.seq: a total order for the "newest first" listings

Revision ID: 0009
Revises: 0008

23 Nov 2026. `GET /v1/projects/{id}/jobs` and `/analyses` promise newest first but ordered by `created_at` with the
random UUID as tie-break, so rows written inside one clock tick came back in an arbitrary order:

* two jobs submitted back to back can share `created_at` (microseconds, but one tick on a fast host);
* every analysis of a job shares it, because `analysis_run.created_at` is the snapshot timestamp and is truncated to
  the second on purpose — eight items of one job were listed in random order.

`seq` (bigint, NOT NULL, server default 0) carries insertion order: `db.models.next_seq()` fills it with microseconds
since the epoch from a clock that neither repeats nor steps back within a process. Existing rows are backfilled with
1..N in `created_at` order (per table), far below any clock value, so they keep their relative order and stay older
than anything inserted later. The two per-project listing indexes move from `created_at` to `seq`; the queue index
`(state, created_at)` is untouched, the worker still claims the oldest job first by `created_at`.

Column add and index swap only; no row is deleted and no other value is rewritten. SQLite adds the column in place
(`recreate='never'`) because it has a non-null default.
"""
import sqlalchemy as sa
from alembic import op


revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None

# table -> (primary key column, per-project listing index)
TABLES = {
    'analysis_job': ('job_id', 'analysis_job_project_idx'),
    'analysis_run': ('analysis_id', 'analysis_run_project_idx'),
}


def _backfill(table: str, pk: str) -> None:
    """1..N in created_at order, written one statement per row: the workspace is a local database of at most a few
    thousand analyses, and this keeps the statement portable between SQLite and PostgreSQL (no window function in an
    UPDATE, no backend-specific epoch arithmetic on a stored timestamp)."""
    bind = op.get_bind()
    ids = [row[0] for row in bind.execute(sa.text(f'SELECT {pk} FROM {table} ORDER BY created_at, {pk}'))]
    stmt = sa.text(f'UPDATE {table} SET seq = :seq WHERE {pk} = :pk')
    for n, pk_value in enumerate(ids, start=1):
        bind.execute(stmt, {'seq': n, 'pk': pk_value})


def upgrade() -> None:
    for table, (pk, index) in TABLES.items():
        with op.batch_alter_table(table, recreate='never') as batch_op:
            batch_op.add_column(sa.Column('seq', sa.BigInteger(), server_default=sa.text('0'), nullable=False))
        _backfill(table, pk)
        op.drop_index(index, table_name=table)
        op.create_index(index, table, ['project_id', 'seq', pk])


def downgrade() -> None:
    for table, (pk, index) in TABLES.items():
        op.drop_index(index, table_name=table)
        op.create_index(index, table, ['project_id', 'created_at', pk])
        with op.batch_alter_table(table, recreate='never') as batch_op:
            batch_op.drop_column('seq')
