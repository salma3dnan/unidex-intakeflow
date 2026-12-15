BEGIN;

-- Running downgrade b81e4c2d9a10 -> a7c3e1d2b410

DROP INDEX ix_student_documents_owner;

DROP TABLE student_documents;

DROP INDEX ix_audit_entity;

DROP INDEX ix_audit_created;

DROP TABLE audit_events;

DROP INDEX ix_research_changes_status;

DROP TABLE research_changes;

UPDATE alembic_version SET version_num='a7c3e1d2b410' WHERE alembic_version.version_num = 'b81e4c2d9a10';

COMMIT;

