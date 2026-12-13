"""Validate document correction reasons at the relational boundary.

Revision ID: 8bd5912c0220
Revises: 594880aa8db5
"""
from alembic import op

revision = '8bd5912c0220'
down_revision = '594880aa8db5'
branch_labels = None
depends_on = None

CONSTRAINT = "(status = 'correction' AND correction_reason IS NOT NULL AND correction_reason IN ('unreadable', 'expired', 'missing_page', 'mismatch', 'other')) OR (status <> 'correction' AND correction_reason IS NULL)"


def upgrade():
    # Batch mode supports SQLite's limited ALTER TABLE and PostgreSQL natively.
    with op.batch_alter_table('document_requirements') as batch:
        batch.create_check_constraint('ck_doc_reason_consistency', CONSTRAINT)


def downgrade():
    with op.batch_alter_table('document_requirements') as batch:
        batch.drop_constraint('ck_doc_reason_consistency', type_='check')
