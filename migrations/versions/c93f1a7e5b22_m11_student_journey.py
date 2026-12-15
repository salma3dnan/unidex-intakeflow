"""M11: student academic profile, application requests and application messages.

Additive only: no existing table or row is changed.

Revision ID: c93f1a7e5b22
Revises: b81e4c2d9a10
"""
from alembic import op
import sqlalchemy as sa

revision = 'c93f1a7e5b22'
down_revision = 'b81e4c2d9a10'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('student_profiles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('qualification', sa.String(20)), sa.Column('english_test', sa.String(10)), sa.Column('english_score', sa.Float()),
        sa.Column('budget_myr', sa.Integer()), sa.Column('preferred_field', sa.String(30)), sa.Column('preferred_level', sa.String(30)),
        sa.Column('preferred_state', sa.String(30)), sa.Column('student_type', sa.String(15), nullable=False, server_default='international'),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("english_test IN ('ielts','toefl_ibt','pte','muet','none') OR english_test IS NULL", name='ck_profile_english_test'),
        sa.CheckConstraint("student_type IN ('international','local')", name='ck_profile_student_type'))
    op.create_table('student_applications',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('reference', sa.String(16), nullable=False, unique=True),
        sa.Column('student_account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('programme_id', sa.String(180), nullable=False), sa.Column('institution_id', sa.String(100), nullable=False),
        sa.Column('programme_title', sa.String(250), nullable=False),
        sa.Column('status', sa.String(24), nullable=False, server_default='submitted'), sa.Column('eligibility', sa.String(24), nullable=False),
        sa.Column('assigned_staff_id', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('created_at', sa.DateTime(), nullable=False), sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("status IN ('submitted','under_review','info_requested','sent_to_institution','offer_received','unsuccessful','withdrawn')", name='ck_application_status'),
        sa.CheckConstraint("eligibility IN ('confirmed','possible','insufficient_information','not_typical_pathway')", name='ck_application_eligibility'),
        sa.UniqueConstraint('student_account_id', 'programme_id', name='uq_application_student_programme'))
    op.create_index('ix_applications_status', 'student_applications', ['status', 'updated_at'])
    op.create_table('application_messages',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('application_id', sa.Integer(), sa.ForeignKey('student_applications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sender_kind', sa.String(10), nullable=False), sa.Column('sender_id', sa.Integer(), nullable=False),
        sa.Column('body', sa.Text(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("sender_kind IN ('student','staff','system')", name='ck_message_sender'))
    op.create_index('ix_messages_application', 'application_messages', ['application_id', 'created_at'])


def downgrade():
    op.drop_index('ix_messages_application', 'application_messages'); op.drop_table('application_messages')
    op.drop_index('ix_applications_status', 'student_applications'); op.drop_table('student_applications')
    op.drop_table('student_profiles')
