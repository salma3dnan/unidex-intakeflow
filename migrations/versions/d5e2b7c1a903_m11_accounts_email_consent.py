"""M11: account tokens (email verification, password reset), email outbox, consent records. Additive only.

Revision ID: d5e2b7c1a903
Revises: c93f1a7e5b22
"""
from alembic import op
import sqlalchemy as sa

revision = 'd5e2b7c1a903'
down_revision = 'c93f1a7e5b22'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('account_tokens',
        sa.Column('id', sa.Integer(), primary_key=True), sa.Column('kind', sa.String(20), nullable=False),
        sa.Column('student_account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(64), nullable=False, unique=True), sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.Column('used_at', sa.DateTime()), sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("kind IN ('verify_email','reset_password')", name='ck_token_kind'))
    op.create_table('email_outbox',
        sa.Column('id', sa.Integer(), primary_key=True), sa.Column('to_address', sa.String(120), nullable=False),
        sa.Column('template', sa.String(40), nullable=False), sa.Column('language', sa.String(2), nullable=False, server_default='ar'),
        sa.Column('params', sa.Text(), nullable=False, server_default='{}'), sa.Column('status', sa.String(10), nullable=False, server_default='queued'),
        sa.Column('attempts', sa.Integer(), nullable=False, server_default='0'), sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('sent_at', sa.DateTime()),
        sa.CheckConstraint("status IN ('queued','sent','failed','discarded')", name='ck_outbox_status'))
    op.create_index('ix_outbox_status', 'email_outbox', ['status', 'created_at'])
    op.create_table('consent_records',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='SET NULL')),
        sa.Column('kind', sa.String(20), nullable=False), sa.Column('version', sa.String(20), nullable=False),
        sa.Column('granted', sa.Boolean(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("kind IN ('privacy_policy','terms','email_updates')", name='ck_consent_kind'))
    op.create_index('ix_consent_student', 'consent_records', ['student_account_id', 'kind'])


def downgrade():
    op.drop_index('ix_consent_student', 'consent_records'); op.drop_table('consent_records')
    op.drop_index('ix_outbox_status', 'email_outbox'); op.drop_table('email_outbox')
    op.drop_table('account_tokens')
