"""M11: research change approvals, persistent audit events, private student document metadata.

Additive only: no existing table or row is changed.

Revision ID: b81e4c2d9a10
Revises: a7c3e1d2b410
"""
from alembic import op
import sqlalchemy as sa

revision = 'b81e4c2d9a10'
down_revision = 'a7c3e1d2b410'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('research_changes',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('record_kind', sa.String(20), nullable=False),
        sa.Column('record_id', sa.String(180), nullable=False),
        sa.Column('field', sa.String(40), nullable=False),
        sa.Column('new_value', sa.Text(), nullable=False),
        sa.Column('source_url', sa.String(500), nullable=False),
        sa.Column('source_title', sa.String(200)),
        sa.Column('note', sa.String(500)),
        sa.Column('status', sa.String(12), nullable=False, server_default='pending'),
        sa.Column('origin', sa.String(20), nullable=False, server_default='form'),
        sa.Column('proposed_by', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('proposed_at', sa.DateTime(), nullable=False),
        sa.Column('reviewed_by', sa.Integer(), sa.ForeignKey('staff.id', ondelete='SET NULL')),
        sa.Column('reviewed_at', sa.DateTime()),
        sa.Column('review_note', sa.String(300)),
        sa.CheckConstraint("record_kind IN ('institution','programme')", name='ck_research_change_kind'),
        sa.CheckConstraint("status IN ('pending','approved','rejected','applied')", name='ck_research_change_status'))
    op.create_index('ix_research_changes_status', 'research_changes', ['status', 'proposed_at'])
    op.create_table('audit_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('actor_type', sa.String(10), nullable=False),
        sa.Column('actor_id', sa.Integer()),
        sa.Column('action', sa.String(60), nullable=False),
        sa.Column('entity', sa.String(40)),
        sa.Column('entity_ref', sa.String(180)),
        sa.Column('outcome', sa.String(10), nullable=False, server_default='ok'),
        sa.Column('detail', sa.String(300)),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("actor_type IN ('staff','student','system','public')", name='ck_audit_actor'),
        sa.CheckConstraint("outcome IN ('ok','denied','error')", name='ck_audit_outcome'))
    op.create_index('ix_audit_created', 'audit_events', ['created_at'])
    op.create_index('ix_audit_entity', 'audit_events', ['entity', 'entity_ref'])
    op.create_table('student_documents',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_account_id', sa.Integer(), sa.ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('doc_type', sa.String(30), nullable=False),
        sa.Column('storage_key', sa.String(64), nullable=False, unique=True),
        sa.Column('content_type', sa.String(40), nullable=False),
        sa.Column('size_bytes', sa.Integer(), nullable=False),
        sa.Column('sha256', sa.String(64), nullable=False),
        sa.Column('status', sa.String(10), nullable=False, server_default='stored'),
        sa.Column('uploaded_by_kind', sa.String(10), nullable=False),
        sa.Column('uploaded_by_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('retention_until', sa.Date()),
        sa.Column('deleted_at', sa.DateTime()),
        sa.CheckConstraint("doc_type IN ('passport','transcript','certificate','english_test','photo','offer_letter','other')", name='ck_document_type'),
        sa.CheckConstraint("status IN ('stored','deleted')", name='ck_document_status'),
        sa.CheckConstraint("uploaded_by_kind IN ('staff','student')", name='ck_document_uploader'))
    op.create_index('ix_student_documents_owner', 'student_documents', ['student_account_id', 'status'])


def downgrade():
    op.drop_index('ix_student_documents_owner', 'student_documents'); op.drop_table('student_documents')
    op.drop_index('ix_audit_entity', 'audit_events'); op.drop_index('ix_audit_created', 'audit_events'); op.drop_table('audit_events')
    op.drop_index('ix_research_changes_status', 'research_changes'); op.drop_table('research_changes')
