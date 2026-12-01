"""comparison.seq, model_comparison.seq, import_dataset.seq: insertion order for the remaining workspace listings

Revision ID: 0013
Revises: 0012

29 Nov 2026. Migration 0011 gave `analysis_job` and `analysis_run` a `seq` column and left the other workspace listings
on `created_at` (db-design §10i), on the grounds that their timestamps come from `workspace_store.now()` with
microseconds and a single writer. Two cases break that assumption:

* the wall clock is not monotonic: a time-sync step backwards between two requests (seen under WSL2/Docker) gives the
  later row the earlier `created_at`. `tests/test_agreement.py::test_cmp06_…` failed this way once on 29 Nov 2026 in
  `make docker-test DF_TEST_BACKEND=sqlite`: the agreement series listed the 3rd saved comparison before the 2nd;
* `package.restore` writes one `created_at` (the import time) on every dataset, comparison and model comparison of a
  restored project, so those listings fell back to the random UUID tie-break and the agreement series of a restored
  project was in arbitrary order.

`seq` (bigint, NOT NULL, server default 0) is filled by `db.models.next_seq()` exactly as in 0011. Existing rows are
backfilled with 1..N in `created_at` order (per table, the row id breaking ties), far below any clock value, so they
keep the order they were listed in and stay older than anything inserted later. The two listing indexes that carried
`created_at` move to `seq`: `comparison_analysis_idx` and `model_comparison_project_idx`. `import_dataset_project_idx`
`(project_id, state)` and `comparison_dataset_idx` are unchanged.

Column add and index swap only; no row is deleted and no other value is rewritten. SQLite adds the column in place
(`recreate='never'`) because it has a non-null default. `project` is not touched: its listing sorts by name, by size
or by `updated_at` ("recently changed"), none of which is insertion order.
"""
import sqlalchemy as sa
from alembic import op


revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None

# table -> (primary key column, listing index to move from created_at to seq and its leading column, or None)
TABLES = {
    'import_dataset': ('dataset_id', None),
    'comparison': ('comparison_id', ('comparison_analysis_idx', 'analysis_id')),
    'model_comparison': ('comparison_id', ('model_comparison_project_idx', 'project_id')),
}


def _backfill(table: str, pk: str) -> None:
    """1..N in created_at order, one statement per row, as in 0011 (portable between SQLite and PostgreSQL; a local
    workspace holds at most a few thousand of these rows)."""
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
        if index is not None:
            name, lead = index
            op.drop_index(name, table_name=table)
            op.create_index(name, table, [lead, 'seq', pk])


def downgrade() -> None:
    for table, (pk, index) in TABLES.items():
        if index is not None:
            name, lead = index
            op.drop_index(name, table_name=table)
            op.create_index(name, table, [lead, 'created_at', pk])
        with op.batch_alter_table(table, recreate='never') as batch_op:
            batch_op.drop_column('seq')
