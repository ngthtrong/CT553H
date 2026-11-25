"""clinvar_snapshot: hold more than one ClinVar snapshot at a time, one of them active

Revision ID: 0009
Revises: 0008

plan-system 3.2 (23 Nov 2026). Until now `clinvar_variant` had `variation_id` alone as its primary key, so loading a
new ClinVar file replaced the old one and there was no way to compare the two. A new snapshot now lands beside the
one in use: `clinvar_snapshot` holds one row per loaded file and exactly one of them is `active`, and every variant
row names its snapshot.

Activation is a flag, not a copy: nothing moves when a snapshot becomes the one that answers requests.

**The table is rebuilt on SQLite** (the primary key changes), which on the real reference of about 2.3 M rows takes a
while and needs the space for a copy. Take a backup first (`make backup`), as for every migration. On PostgreSQL the
primary key is replaced in place.

Saved analyses are untouched: their ClinVar overlay lives in `analysis_run.annotation_snapshot`, which is written
once and never read back from these tables (A-6, FR-22). That is what DATA-04 asserts.
"""
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None

STATES = "state IN ('active','available')"


def upgrade() -> None:
    op.create_table(
        'clinvar_snapshot',
        sa.Column('snapshot_id', sa.String(length=36), nullable=False),
        sa.Column('clinvar_file_date', sa.Date(), nullable=False),
        sa.Column('source_id', sa.Text(), nullable=False),
        sa.Column('scope', sa.Text(), nullable=False),
        sa.Column('state', sa.Text(), nullable=False, server_default='available'),
        sa.Column('loaded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('variant_count', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('notes', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('snapshot_id', name='pk_clinvar_snapshot'),
        sa.ForeignKeyConstraint(['source_id'], ['data_source.source_id'], name='fk_clinvar_snapshot_source'),
        sa.CheckConstraint(STATES, name='state'),
        sa.CheckConstraint('variant_count >= 0', name='variant_count_nonneg'),
    )
    # At most one active snapshot, enforced by the database rather than by whoever writes next.
    op.create_index('clinvar_snapshot_one_active', 'clinvar_snapshot', ['state'], unique=True,
                    sqlite_where=sa.text("state = 'active'"), postgresql_where=sa.text("state = 'active'"))
    op.create_index('clinvar_snapshot_date_idx', 'clinvar_snapshot', ['clinvar_file_date'])

    # The rows that are already loaded become one snapshot, active, so nothing changes for a running instance.
    conn = op.get_bind()
    existing = conn.execute(sa.text(
        'SELECT MAX(clinvar_file_date) AS d, MIN(source_id) AS s, COUNT(*) AS n FROM clinvar_variant')).mappings().one()
    first_id = '00000000-0000-0000-0000-00000000c1a0'          # fixed, so the migration is reproducible
    if existing['n']:
        conn.execute(sa.text(
            'INSERT INTO clinvar_snapshot (snapshot_id, clinvar_file_date, source_id, scope, state, loaded_at, '
            'variant_count, notes) VALUES (:i, :d, :s, :sc, :st, :t, :n, NULL)'),
            {'i': first_id, 'd': existing['d'], 's': existing['s'], 'sc': 'unknown', 'st': 'active',
             't': datetime.now(UTC), 'n': existing['n']})

    with op.batch_alter_table('clinvar_variant', recreate='always') as batch_op:
        batch_op.add_column(sa.Column('snapshot_id', sa.String(length=36), nullable=True))
    if existing['n']:
        conn.execute(sa.text('UPDATE clinvar_variant SET snapshot_id = :i'), {'i': first_id})

    with op.batch_alter_table('clinvar_variant', recreate='always') as batch_op:
        batch_op.alter_column('snapshot_id', existing_type=sa.String(length=36), nullable=False)
        batch_op.drop_constraint('pk_clinvar_variant', type_='primary')
        batch_op.create_primary_key('pk_clinvar_variant', ['snapshot_id', 'variation_id'])
        batch_op.create_foreign_key('fk_clinvar_variant_snapshot', 'clinvar_snapshot',
                                    ['snapshot_id'], ['snapshot_id'], ondelete='CASCADE')


def downgrade() -> None:
    # Keep only the active snapshot's rows: the old shape holds one variant_id once.
    conn = op.get_bind()
    conn.execute(sa.text("DELETE FROM clinvar_variant WHERE snapshot_id NOT IN "
                         "(SELECT snapshot_id FROM clinvar_snapshot WHERE state = 'active')"))
    with op.batch_alter_table('clinvar_variant', recreate='always') as batch_op:
        batch_op.drop_constraint('fk_clinvar_variant_snapshot', type_='foreignkey')
        batch_op.drop_constraint('pk_clinvar_variant', type_='primary')
        batch_op.create_primary_key('pk_clinvar_variant', ['variation_id'])
        batch_op.drop_column('snapshot_id')
    op.drop_index('clinvar_snapshot_date_idx', table_name='clinvar_snapshot')
    op.drop_index('clinvar_snapshot_one_active', table_name='clinvar_snapshot')
    op.drop_table('clinvar_snapshot')
