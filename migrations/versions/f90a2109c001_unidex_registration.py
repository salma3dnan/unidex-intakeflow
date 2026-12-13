"""Enable case-unlinked student onboarding; preserve existing linked accounts.

Revision ID: f90a2109c001
Revises: d81a730fa2b5
"""
from alembic import op
import sqlalchemy as sa
revision='f90a2109c001'
down_revision='d81a730fa2b5'
branch_labels=None
depends_on=None

def upgrade():
    # SQLite requires a table rebuild; Alembic batch copy preserves rows, FKs and uniqueness.
    with op.batch_alter_table('student_accounts',recreate='always') as batch:
        batch.alter_column('case_id',existing_type=sa.Integer(),nullable=True)
        batch.add_column(sa.Column('service_interest',sa.String(32),nullable=True))
        batch.add_column(sa.Column('registration_state',sa.String(30),nullable=False,server_default='linked'))
        batch.add_column(sa.Column('registered_at',sa.DateTime(),nullable=True))
        batch.add_column(sa.Column('contact_verified',sa.Boolean(),nullable=False,server_default=sa.false()))
        batch.create_check_constraint('ck_student_registration_state',"registration_state IN ('pending_review','linked')")
        batch.create_check_constraint('ck_student_service_interest',"service_interest IN ('university','english','other') OR service_interest IS NULL")
    op.create_table('student_account_links',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('account_id',sa.Integer(),sa.ForeignKey('student_accounts.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('case_id',sa.Integer(),sa.ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('staff_id',sa.Integer(),sa.ForeignKey('staff.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('evidence_note',sa.String(300),nullable=False),
        sa.Column('linked_at',sa.DateTime(),nullable=False),
        sa.UniqueConstraint('account_id',name='uq_student_link_once'),
        sa.UniqueConstraint('case_id',name='uq_case_link_once'))

def downgrade():
    raise RuntimeError('Student registration and identity-link history cannot be dropped or made non-null automatically')
