"""Add separate synthetic student identity and explicit published snapshots.

Revision ID: c43f0a20d4e1
Revises: 8bd5912c0220
"""
from alembic import op
import sqlalchemy as sa

revision = 'c43f0a20d4e1'
down_revision = '8bd5912c0220'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('student_accounts',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('username',sa.String(80),nullable=False,unique=True),
        sa.Column('display_name',sa.String(100),nullable=False),
        sa.Column('password_hash',sa.String(255),nullable=False),
        sa.Column('case_id',sa.Integer(),sa.ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False,unique=True))
    op.create_table('student_publications',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('case_id',sa.Integer(),sa.ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False,unique=True),
        sa.Column('reference',sa.String(25),nullable=False),
        sa.Column('program_ar',sa.String(160),nullable=False),
        sa.Column('program_en',sa.String(160),nullable=False),
        sa.Column('stage_ar',sa.String(160)),
        sa.Column('stage_en',sa.String(160)),
        sa.Column('summary_ar',sa.String(500),nullable=False),
        sa.Column('summary_en',sa.String(500),nullable=False),
        sa.Column('next_step_ar',sa.String(500)),
        sa.Column('next_step_en',sa.String(500)),
        sa.Column('action_required',sa.Boolean(),nullable=False),
        sa.Column('published',sa.Boolean(),nullable=False),
        sa.Column('published_at',sa.DateTime()))
    op.create_table('student_public_requirements',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('publication_id',sa.Integer(),sa.ForeignKey('student_publications.id',ondelete='CASCADE'),nullable=False),
        sa.Column('label_ar',sa.String(160),nullable=False),
        sa.Column('label_en',sa.String(160),nullable=False),
        sa.Column('status',sa.String(20),nullable=False),
        sa.Column('instruction_ar',sa.String(350)),
        sa.Column('instruction_en',sa.String(350)),
        sa.CheckConstraint("status IN ('needed','received','confirmed','unknown')",name='ck_student_public_req_status'))
    op.create_table('student_public_milestones',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('publication_id',sa.Integer(),sa.ForeignKey('student_publications.id',ondelete='CASCADE'),nullable=False),
        sa.Column('title_ar',sa.String(160),nullable=False),
        sa.Column('title_en',sa.String(160),nullable=False),
        sa.Column('occurred_on',sa.Date()),
        sa.Column('description_ar',sa.String(350)),
        sa.Column('description_en',sa.String(350)))


def downgrade():
    op.drop_table('student_public_milestones')
    op.drop_table('student_public_requirements')
    op.drop_table('student_publications')
    op.drop_table('student_accounts')
