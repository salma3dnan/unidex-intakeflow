# Migration rehearsal — 2026-12-15 (PostgreSQL 16, local, synthetic M10 data)

`DATABASE_URL=postgresql+psycopg://postgres@localhost:55432/m11test python deploy/m11/migration_rehearsal.py`

```
M10 state: a7c3e1d2b410 82 rows {'partners': 3, 'staff': 2, 'stages': 8, 'cases': 7, 'case_events': 28, 'document_requirements': 13,
  'followup_tasks': 7, 'student_accounts': 3, 'student_publications': 2, 'student_public_requirements': 4, 'student_public_milestones': 3,
  'publication_records': 2}
after upgrade: c93f1a7e5b22 counts unchanged: True new tables: ['application_messages', 'audit_events', 'research_changes',
  'student_applications', 'student_documents', 'student_profiles']
after rollback: a7c3e1d2b410 counts unchanged: True M11 tables left: []
re-upgrade: c93f1a7e5b22 counts unchanged: True
REHEARSAL PASSED
```
Upgrade is additive; rollback (`alembic downgrade a7c3e1d2b410`, or `downgrade_to_a7c3e1d2b410.sql`) removes only M11 tables and keeps all M10 rows.
