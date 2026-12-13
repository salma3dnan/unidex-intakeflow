"""M10: public enquiries, personal student invitations, shared rate limiting, deletion log.

Additive only: no existing table or row is changed.

Revision ID: a7c3e1d2b410
Revises: f90a2109c001
"""
from alembic import op
import sqlalchemy as sa

revision = 'a7c3e1d2b410'
down_revision = 'f90a2109c001'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('enquiries',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('reference', sa.String(16), nullable=False, unique=True),
        sa.Column('full_name', sa.String(100), nullable=False),
        sa.Column('email', sa.String(120), nullable=False),
        sa.Column('phone', sa.String(32)),
        sa.Column('country', sa.String(60)),
        sa.Column('service', sa.String(32), nullable=False),
        sa.Column('study_level', sa.String(32)),
        sa.Column('institution_slug', sa.String(80)),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('preferred_language', sa.String(2), nullable=False, server_default='ar'),
        sa.Column('consent_at', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='new'),
        sa.Column('assigned_staff_id', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("service IN ('university','english','summer','application','visa','arrival','accommodation','other')", name='ck_enquiry_service'),
        sa.CheckConstraint("status IN ('new','contacted','in_progress','closed')", name='ck_enquiry_status'),
        sa.CheckConstraint("preferred_language IN ('ar','en')", name='ck_enquiry_language'))
    op.create_index('ix_enquiries_status_created', 'enquiries', ['status', 'created_at'])
    op.create_table('enquiry_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('enquiry_id', sa.Integer(), sa.ForeignKey('enquiries.id', ondelete='CASCADE'), nullable=False),
        sa.Column('actor_id', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('event_type', sa.String(30), nullable=False),
        sa.Column('detail', sa.String(500), nullable=False),
        sa.Column('happened_at', sa.DateTime(), nullable=False))
    op.create_index('ix_enquiry_events_enquiry_id', 'enquiry_events', ['enquiry_id'])
    op.create_table('student_invitations',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(120), nullable=False),
        sa.Column('code_hash', sa.String(64), nullable=False, unique=True),
        sa.Column('created_by_id', sa.Integer(), sa.ForeignKey('staff.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('enquiry_id', sa.Integer(), sa.ForeignKey('enquiries.id', ondelete='SET NULL')),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.Column('used_at', sa.DateTime()),
        sa.Column('account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='SET NULL')),
        sa.Column('revoked_at', sa.DateTime()))
    op.create_index('ix_student_invitations_email', 'student_invitations', ['email'])
    op.create_table('rate_limit_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('bucket', sa.String(32), nullable=False),
        sa.Column('key_hash', sa.String(64), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False))
    op.create_index('ix_rate_limit_lookup', 'rate_limit_events', ['bucket', 'key_hash', 'created_at'])
    op.create_table('deletion_log',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('entity', sa.String(30), nullable=False),
        sa.Column('entity_reference', sa.String(40), nullable=False),
        sa.Column('staff_id', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('reason', sa.String(200), nullable=False),
        sa.Column('deleted_at', sa.DateTime(), nullable=False))


def downgrade():
    raise RuntimeError('Enquiry, invitation and deletion-log history cannot be dropped automatically; restore from backup instead')
