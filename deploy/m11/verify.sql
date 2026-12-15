-- Run before and after the migration on the Neon branch; the counts of existing tables must not change.
SELECT 'alembic_version' AS t, version_num::text AS n FROM alembic_version
UNION ALL SELECT 'staff', count(*)::text FROM staff
UNION ALL SELECT 'cases', count(*)::text FROM cases
UNION ALL SELECT 'case_events', count(*)::text FROM case_events
UNION ALL SELECT 'student_accounts', count(*)::text FROM student_accounts
UNION ALL SELECT 'enquiries', count(*)::text FROM enquiries
UNION ALL SELECT 'student_invitations', count(*)::text FROM student_invitations
UNION ALL SELECT 'publication_records', count(*)::text FROM publication_records
UNION ALL SELECT 'deletion_log', count(*)::text FROM deletion_log;
