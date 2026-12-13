# Architecture & data integrity

```text
Browser UI (static JS, CSS) ── same-origin, signed HttpOnly session cookie ── FastAPI
                                              │
                     Auth / permissions / CSRF / request validation
                                              │
                    SQLAlchemy services + deterministic attention rules
                                              │
             cases ── stage / partner / assigned_staff
                │
         ┌──────┼───────────────┐
         ▼      ▼               ▼
      documents tasks        case_events (audit history)
                                 │
                          analytical transforms + CSV export
```

Seven tables: `staff`, `partners`, `stages`, `cases`, `document_requirements`, `followup_tasks`, `case_events`. Primary keys on all tables; foreign keys for owners, stages, partners and event relationships. Document statuses and staff roles have database check constraints. Case-document names unique within a case.

## Historical integrity
- Every documented status transition, stage transition and task completion/reopening writes an additional `case_events` record.
- Stage events retain previous stage, next stage, duration and reason. Case timeline remains chronological.
- No API supports event edits/deletions. Database-level append-only protection and tamper evidence are **not yet implemented**.
- Newly added stages would require client-approved transition semantics; the seed values are hypothetical.

## Environment notes
- SQLite: local development fallback with SQLite FK enforcement enabled and `create_all` during startup for a clean prototype.
- PostgreSQL: preferred runtime via Compose and initial Alembic migration. Docker/PostgreSQL **not verified** in this build environment.
- Python tests use isolated temporary SQLite files; no project or user data is overwritten.
- All dates generated relative to startup date, so urgency examples remain demonstrable.

## Scope explicitly deferred
Real documents, notifications, messaging, upload APIs, partner logins, public access, bulk import, report scheduling, cross-tenant isolation, real-world migration, Power BI model, deployment pipeline, React/TypeScript frontend.


## M04 independent student portal and publication boundary

`/` staff HTML and `/api/*` original staff controllers remain intact. `/student` is a distinct mobile-first HTML/CSS/JS entrypoint; `/api/student/*` uses separately signed student sessions and public DTO allowlists. Four additive tables are managed by Alembic revision `c43f0a20d4e1`: `student_accounts` (case ownership), `student_publications` (curated snapshot and publication flag/time), `student_public_requirements` (public statuses and instructions) and `student_public_milestones` (approved, chronological notices). This is a snapshot publication system, **not** an event-history mirror or an automatic portal sync. English/Arabic fields are curated; frontends share locale preference through `frontend/i18n.js` but have separate content dictionaries. Public payloads never contain internal cases, delay metrics or staff logs. See `docs/M04_STUDENT_PRIVACY.md`.
