"""Accounts, sessions, project membership, quotas and the audit log (plan-system 9.4, D-S1 `public` profile)

Revision ID: 0012
Revises: 0011

29 Nov 2026, phase D2 of system/plan-blockD-2026-11-29.md. The tables serve the `public` profile only
(`DF_AUTH_MODE=accounts`); with the default `local` mode they stay empty and no existing query changes (R-11).
The shape follows db-design.md §10j and the D-S1 record (system/scope-change-2026-11-29.md):

* `app_user` — one account; `state` is `pending` until the e-mail address is verified (Q2 + Q9 of D-S1).
* `user_session` — a session is stored as the SHA-256 of its token; the plain token never reaches the database, and
  neither does a raw IP address (NFR-09).
* `email_token` — one-time links (`verify`, `reset`), hashed, with an expiry and a use time. A verify link also carries the
  password hash and display name of the registration that produced it, so following a link activates exactly the
  credentials of whoever asked for that link (security review of 30 Nov 2026, DEVIATIONS §38).
* `email_outbox` — every message the application writes; the local profile and the tests read it instead of
  sending, the SMTP sender of the `public` profile empties `body` once sent (FR-79).
* `audit_log` — ids, an action and a small JSON detail; no foreign key, so an entry outlives the account it names.
* `user_quota` — per-account overrides; a null limit means the instance default kept in `app_setting`.
* `app_setting` — instance settings the administrator changes (account cap, default quotas); nothing secret.
* `project.owner_id` — the single owner, **nullable** so every existing local project stays valid; existing projects
  are assigned by `python -m ops.assign_owner`, never here.
* `project_member` — editors and viewers only (the owner is `owner_id`, so "exactly one owner" holds by
  construction); `pending` is an invitation and grants nothing.
* `analysis_job.submitted_by` — who submitted the job, so a worker can stop writing when that member loses the role
  (FR-83); set to null if the account goes.

Deviation from §10j as first written: no `project_invite` purpose in `email_token`. An invitation is accepted by the
invitee **after signing in** (UC-18), so the invitation e-mail is a notice without a bearer link — one less token
that could be forwarded or leaked. Recorded in db-design §10j and DEVIATIONS §34.

`project.owner_id` has no ON DELETE action on purpose: an account that still owns a project cannot be removed until
the application has transferred or deleted that project (FR-77), so a bug there fails loudly instead of leaving a
project nobody can see. Both new columns on existing tables are nullable. PostgreSQL adds and drops them in place; SQLite can neither add
a named foreign key nor drop a foreign-key column with ALTER, so it rebuilds `project` and `analysis_job` in both
directions, with foreign keys off as the Alembic env runs by default (the guard is the one of 0003). A test compares
the rebuilt tables, and every table referring to them, with what 0011 created.
"""
import sqlalchemy as sa
from alembic import op

revision = '0012'
down_revision = '0011'
branch_labels = None
depends_on = None

UUID = sa.String(length=36)
TS = sa.DateTime(timezone=True)


def _refuse_sqlite_with_foreign_keys_on() -> None:
    """SQLite rebuilds `project` and `analysis_job` in both directions (it can neither add a named foreign key nor
    drop a foreign-key column in place); with foreign keys on, dropping the old table would cascade into every child
    table. The Alembic env connects without the pragma, so this only stops a caller that turned it on (as in 0003)."""
    bind = op.get_bind()
    if bind.dialect.name == 'sqlite' and bind.execute(sa.text('PRAGMA foreign_keys')).scalar():
        raise RuntimeError('run this migration with PRAGMA foreign_keys=OFF (the Alembic env does so by default)')


def upgrade() -> None:
    op.create_table(
        'app_user',
        sa.Column('user_id', UUID, nullable=False),
        sa.Column('email', sa.Text(), nullable=False),
        sa.Column('display_name', sa.Text(), nullable=False),
        sa.Column('password_hash', sa.Text(), nullable=False),
        sa.Column('role', sa.Text(), server_default='researcher', nullable=False),
        sa.Column('state', sa.Text(), server_default='pending', nullable=False),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('last_seen_at', TS, nullable=True),
        sa.Column('failed_logins', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('locked_until', TS, nullable=True),
        sa.Column('deletion_notice_at', TS, nullable=True),
        sa.PrimaryKeyConstraint('user_id', name=op.f('pk_app_user')),
        sa.UniqueConstraint('email', name=op.f('uq_app_user_email')),
        sa.CheckConstraint("role IN ('researcher','admin')", name=op.f('ck_app_user_role')),
        sa.CheckConstraint("state IN ('pending','active','locked','deleting')", name=op.f('ck_app_user_state')),
        sa.CheckConstraint('length(email) BETWEEN 3 AND 254', name=op.f('ck_app_user_email_length')),
        sa.CheckConstraint('length(display_name) BETWEEN 1 AND 100', name=op.f('ck_app_user_display_name_length')),
        sa.CheckConstraint('failed_logins >= 0', name=op.f('ck_app_user_failed_logins_nonneg')),
    )

    op.create_table(
        'user_session',
        sa.Column('session_id_hash', sa.CHAR(length=64), nullable=False),
        sa.Column('user_id', UUID, nullable=False),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('expires_at', TS, nullable=False),
        sa.Column('last_seen_at', TS, nullable=False),
        sa.Column('user_agent_hash', sa.CHAR(length=64), nullable=True),
        sa.PrimaryKeyConstraint('session_id_hash', name=op.f('pk_user_session')),
        sa.ForeignKeyConstraint(['user_id'], ['app_user.user_id'], name=op.f('fk_user_session_user_id_app_user'),
                                ondelete='CASCADE'),
        sa.CheckConstraint('expires_at > created_at', name=op.f('ck_user_session_expiry_after_creation')),
    )
    op.create_index('user_session_user_idx', 'user_session', ['user_id'])
    op.create_index('user_session_expiry_idx', 'user_session', ['expires_at'])

    op.create_table(
        'email_token',
        sa.Column('token_hash', sa.CHAR(length=64), nullable=False),
        sa.Column('purpose', sa.Text(), nullable=False),
        sa.Column('user_id', UUID, nullable=False),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('expires_at', TS, nullable=False),
        sa.Column('used_at', TS, nullable=True),
        # verify links only: the credentials of the registration that produced this link (D6 security review)
        sa.Column('password_hash', sa.Text(), nullable=True),
        sa.Column('display_name', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('token_hash', name=op.f('pk_email_token')),
        sa.ForeignKeyConstraint(['user_id'], ['app_user.user_id'], name=op.f('fk_email_token_user_id_app_user'),
                                ondelete='CASCADE'),
        sa.CheckConstraint("purpose IN ('verify','reset')", name=op.f('ck_email_token_purpose')),
        sa.CheckConstraint('expires_at > created_at', name=op.f('ck_email_token_expiry_after_creation')),
    )
    op.create_index('email_token_user_idx', 'email_token', ['user_id', 'purpose'])

    op.create_table(
        'email_outbox',
        sa.Column('message_id', UUID, nullable=False),
        sa.Column('to_address', sa.Text(), nullable=False),
        sa.Column('template', sa.Text(), nullable=False),
        sa.Column('body', sa.Text(), nullable=True),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('sent_at', TS, nullable=True),
        sa.Column('attempts', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('last_error', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('message_id', name=op.f('pk_email_outbox')),
        sa.CheckConstraint("template IN ('verify','reset','invitation','deletion_notice','member_notice','ownership_transfer')",
                           name=op.f('ck_email_outbox_template')),
        sa.CheckConstraint('attempts >= 0', name=op.f('ck_email_outbox_attempts_nonneg')),
    )
    op.create_index('email_outbox_pending_idx', 'email_outbox', ['sent_at', 'created_at'])

    op.create_table(
        'audit_log',
        sa.Column('event_id', sa.BigInteger().with_variant(sa.Integer(), 'sqlite'), autoincrement=True,
                  nullable=False),
        sa.Column('at', TS, nullable=False),
        sa.Column('actor_id', UUID, nullable=True),
        sa.Column('action', sa.Text(), nullable=False),
        sa.Column('target_id', sa.Text(), nullable=True),
        sa.Column('detail', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('event_id', name=op.f('pk_audit_log')),
        sa.CheckConstraint('length(action) BETWEEN 1 AND 64', name=op.f('ck_audit_log_action_length')),
    )
    op.create_index('audit_log_at_idx', 'audit_log', ['at'])
    op.create_index('audit_log_actor_idx', 'audit_log', ['actor_id', 'at'])

    op.create_table(
        'user_quota',
        sa.Column('user_id', UUID, nullable=False),
        sa.Column('max_projects', sa.Integer(), nullable=True),
        sa.Column('max_jobs_per_day', sa.Integer(), nullable=True),
        sa.Column('max_items_per_job', sa.Integer(), nullable=True),
        sa.Column('max_storage_bytes', sa.BigInteger(), nullable=True),
        sa.Column('updated_at', TS, nullable=False),
        sa.PrimaryKeyConstraint('user_id', name=op.f('pk_user_quota')),
        sa.ForeignKeyConstraint(['user_id'], ['app_user.user_id'], name=op.f('fk_user_quota_user_id_app_user'),
                                ondelete='CASCADE'),
        sa.CheckConstraint('(max_projects IS NULL OR max_projects >= 0) AND '
                           '(max_jobs_per_day IS NULL OR max_jobs_per_day >= 0) AND '
                           '(max_items_per_job IS NULL OR max_items_per_job >= 0) AND '
                           '(max_storage_bytes IS NULL OR max_storage_bytes >= 0)',
                           name=op.f('ck_user_quota_limits_nonneg')),
    )

    op.create_table(
        'app_setting',
        sa.Column('key', sa.Text(), nullable=False),
        sa.Column('value', sa.JSON(), nullable=False),
        sa.Column('updated_at', TS, nullable=False),
        sa.PrimaryKeyConstraint('key', name=op.f('pk_app_setting')),
        sa.CheckConstraint('length(key) BETWEEN 1 AND 100', name=op.f('ck_app_setting_key_length')),
    )

    op.create_table(
        'project_member',
        sa.Column('project_id', UUID, nullable=False),
        sa.Column('user_id', UUID, nullable=False),
        sa.Column('role', sa.Text(), nullable=False),
        sa.Column('state', sa.Text(), server_default='pending', nullable=False),
        sa.Column('invited_by', UUID, nullable=True),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('accepted_at', TS, nullable=True),
        sa.PrimaryKeyConstraint('project_id', 'user_id', name=op.f('pk_project_member')),
        sa.ForeignKeyConstraint(['project_id'], ['project.project_id'],
                                name=op.f('fk_project_member_project_id_project'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['app_user.user_id'],
                                name=op.f('fk_project_member_user_id_app_user'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['invited_by'], ['app_user.user_id'],
                                name=op.f('fk_project_member_invited_by_app_user'), ondelete='SET NULL'),
        sa.CheckConstraint("role IN ('editor','viewer')", name=op.f('ck_project_member_role')),
        sa.CheckConstraint("state IN ('pending','active')", name=op.f('ck_project_member_state')),
        sa.CheckConstraint("(state = 'active') = (accepted_at IS NOT NULL)",
                           name=op.f('ck_project_member_accepted_when_active')),
    )
    op.create_index('project_member_user_idx', 'project_member', ['user_id', 'state'])

    _refuse_sqlite_with_foreign_keys_on()
    with op.batch_alter_table('project', recreate='auto') as batch_op:
        batch_op.add_column(sa.Column('owner_id', UUID, nullable=True))
        batch_op.create_foreign_key(op.f('fk_project_owner_id_app_user'), 'app_user', ['owner_id'], ['user_id'])
    op.create_index('project_owner_idx', 'project', ['owner_id', 'updated_at'])

    with op.batch_alter_table('analysis_job', recreate='auto') as batch_op:
        batch_op.add_column(sa.Column('submitted_by', UUID, nullable=True))
        batch_op.create_foreign_key(op.f('fk_analysis_job_submitted_by_app_user'), 'app_user', ['submitted_by'],
                                    ['user_id'], ondelete='SET NULL')


def downgrade() -> None:
    _refuse_sqlite_with_foreign_keys_on()
    with op.batch_alter_table('analysis_job', recreate='auto') as batch_op:
        batch_op.drop_constraint(op.f('fk_analysis_job_submitted_by_app_user'), type_='foreignkey')
        batch_op.drop_column('submitted_by')
    op.drop_index('project_owner_idx', table_name='project')
    with op.batch_alter_table('project', recreate='auto') as batch_op:
        batch_op.drop_constraint(op.f('fk_project_owner_id_app_user'), type_='foreignkey')
        batch_op.drop_column('owner_id')
    op.drop_index('project_member_user_idx', table_name='project_member')
    op.drop_table('project_member')
    op.drop_table('app_setting')
    op.drop_table('user_quota')
    op.drop_index('audit_log_actor_idx', table_name='audit_log')
    op.drop_index('audit_log_at_idx', table_name='audit_log')
    op.drop_table('audit_log')
    op.drop_index('email_outbox_pending_idx', table_name='email_outbox')
    op.drop_table('email_outbox')
    op.drop_index('email_token_user_idx', table_name='email_token')
    op.drop_table('email_token')
    op.drop_index('user_session_expiry_idx', table_name='user_session')
    op.drop_index('user_session_user_idx', table_name='user_session')
    op.drop_table('user_session')
    op.drop_table('app_user')
