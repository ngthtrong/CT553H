"""uniprot_feature, feature_snapshot: the extended annotation layer (plan-system 2.4)

Revision ID: 0010
Revises: 0009

The curated UniProt sequence features of a protein — modified residue, cross-link, region, motif, domain,
compositional bias — so a tile can be read beside what is already known about those residues.

Two tables, following the shape 0009 introduced for ClinVar: `feature_snapshot` holds one row per loaded feature
file and exactly one of them is `active`, and every feature row names its snapshot. A newer release therefore lands
beside the one in use and becomes the one that answers requests only when it is activated, so a saved analysis is
never re-annotated behind the reader's back (A-6, FR-22).

**Why the snapshot records two releases.** The feature file and the protein sequences this service serves are not
necessarily the same UniProt release (23 Nov 2026: features 2026_04, sequences 2026_03). A feature coordinate is
only meaningful against the sequence it was curated on, so `feature_snapshot` stores both `feature_release` and the
`reference_release` it was matched against, and the ETL loads a protein's features **only** when the two sequences
are byte-for-byte identical. Nothing here shifts or realigns a coordinate.

`feature_index` is the ordinal of the feature within its protein in a deterministic order (kind, start, end, note),
not a UniProt identifier: most feature types have none. It exists so that re-loading the same file updates rows in
place instead of deleting and re-inserting them (ETL-02).

`feature_protein_excluded` names the proteins the load deliberately skipped, with why. Without it an accession with
no row in `uniprot_feature` would be ambiguous — no curated feature of these kinds, or not comparable at all — and
the interface would have to answer "no features" where the honest answer is "not comparable". On 23 Nov 2026 the
2026_03 reference and the 2026_04 features differ for 3 of 20 431 proteins, so the table is small by construction.
"""
import sqlalchemy as sa
from alembic import op

revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None

KINDS = ("kind IN ('Modified residue','Cross-link','Region','Motif','Domain','Compositional bias')")


def upgrade() -> None:
    op.create_table(
        'feature_snapshot',
        sa.Column('snapshot_id', sa.String(length=36), nullable=False),
        sa.Column('source_id', sa.Text(), nullable=False),
        sa.Column('feature_release', sa.Text(), nullable=False),
        sa.Column('reference_release', sa.Text(), nullable=False),
        sa.Column('kinds', sa.JSON(), nullable=False),
        sa.Column('state', sa.Text(), nullable=False, server_default='available'),
        sa.Column('loaded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('feature_count', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('protein_comparable', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('protein_not_comparable', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('notes', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('snapshot_id', name='pk_feature_snapshot'),
        sa.ForeignKeyConstraint(['source_id'], ['data_source.source_id'], name='fk_feature_snapshot_source'),
        sa.CheckConstraint("state IN ('active','available')", name='state'),
        sa.CheckConstraint('feature_count >= 0', name='feature_count_nonneg'),
        sa.CheckConstraint('protein_comparable >= 0 AND protein_not_comparable >= 0', name='protein_counts_nonneg'),
    )
    # At most one active snapshot, enforced by the database rather than by whoever writes next (as in 0009).
    op.create_index('feature_snapshot_one_active', 'feature_snapshot', ['state'], unique=True,
                    sqlite_where=sa.text("state = 'active'"), postgresql_where=sa.text("state = 'active'"))
    op.create_index('feature_snapshot_release_idx', 'feature_snapshot', ['feature_release'])

    op.create_table(
        'uniprot_feature',
        sa.Column('snapshot_id', sa.String(length=36), nullable=False),
        sa.Column('uniprot_acc', sa.Text(), nullable=False),
        sa.Column('feature_index', sa.Integer(), nullable=False),
        sa.Column('kind', sa.Text(), nullable=False),
        sa.Column('start_pos', sa.Integer(), nullable=False),
        sa.Column('end_pos', sa.Integer(), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('evidence', sa.Text(), nullable=True),
        sa.Column('source_id', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('snapshot_id', 'uniprot_acc', 'feature_index', name='pk_uniprot_feature'),
        sa.ForeignKeyConstraint(['snapshot_id'], ['feature_snapshot.snapshot_id'],
                                name='fk_uniprot_feature_snapshot', ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['uniprot_acc'], ['protein.uniprot_acc'],
                                name='fk_uniprot_feature_protein', ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['data_source.source_id'], name='fk_uniprot_feature_source'),
        sa.CheckConstraint('feature_index >= 1', name='index_pos'),
        sa.CheckConstraint('start_pos >= 1', name='start_pos_pos'),
        sa.CheckConstraint('end_pos >= start_pos', name='end_after_start'),
        sa.CheckConstraint(KINDS, name='kind'),
    )
    # The overlay asks for the features that overlap one tile: 28 residues of one accession.
    op.create_index('uniprot_feature_pos_idx', 'uniprot_feature', ['uniprot_acc', 'start_pos'])

    op.create_table(
        'feature_protein_excluded',
        sa.Column('snapshot_id', sa.String(length=36), nullable=False),
        sa.Column('uniprot_acc', sa.Text(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('snapshot_id', 'uniprot_acc', name='pk_feature_protein_excluded'),
        sa.ForeignKeyConstraint(['snapshot_id'], ['feature_snapshot.snapshot_id'],
                                name='fk_feature_protein_excluded_snapshot', ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['uniprot_acc'], ['protein.uniprot_acc'],
                                name='fk_feature_protein_excluded_protein', ondelete='CASCADE'),
        sa.CheckConstraint("reason IN ('sequence_changed','absent_from_feature_release')", name='reason'),
    )


def downgrade() -> None:
    op.drop_table('feature_protein_excluded')
    op.drop_index('uniprot_feature_pos_idx', table_name='uniprot_feature')
    op.drop_table('uniprot_feature')
    op.drop_index('feature_snapshot_release_idx', table_name='feature_snapshot')
    op.drop_index('feature_snapshot_one_active', table_name='feature_snapshot')
    op.drop_table('feature_snapshot')
