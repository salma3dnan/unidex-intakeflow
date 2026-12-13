# Milestone 02 technical review and file-change summary

**Scope:** existing Milestone 01 project, no repository recreation, no unrelated workspace edits, no GitHub push. Existing M01 tests retained; changes are incremental. UI retains The Departure Desk design direction and #274E40 / #F6F3EC / #A4482F palette.

## Issue, severity, evidence, change, verification

| Review item | Severity | M01 evidence | M02 disposition |
|---|---|---|---|
| Document status/correction-reason inconsistency | Medium | DB allowed `correction` with null reason; app validation alone insufficient | New DB CHECK + Alembic revision; invalid raw DB update rejected in both fresh/test and upgrade checks |
| Stage age negative and false zero | Medium | `max((now-start).days,0)` silently represented future timestamps as zero | Shared UTC elapsed calculation returns null; staged change blocked on future start; regression test |
| API vs SQL stage-time definition mismatch | Medium | Python used elapsed days; PostgreSQL SQL used MYT calendar-day crossings, while an exported value was labeled calendar days | SQL definitions aligned to elapsed UTC, event durations store precise seconds; SQLite SQL reconciliation passed; PG views still unverified |
| Case write/history atomicity | High if broken | M01 wrote both in one transaction, without a deliberate failure test | Simulated DB failure before flush on document/stage/task; all state and event changes rolled back together, three tests |
| Cross-staff record ID manipulation | High if exploitable | Existing ownership checks were present, but nested-ID attempts lacked coverage | Tests confirm `403` for other cases, `404` for foreign nested IDs, and scoped briefing/analytics/exports; no exploit observed |
| Concurrent changes to same case | Medium | No explicit case write locks | PostgreSQL write routes now lock case row using `FOR UPDATE`; SQLite cannot emulate PG row-lock semantics and no PG concurrency test available |
| Stage reason accepts all-whitespace | Low | Minimum length accepted spaces | Trim and validate meaningful text; 422 with no history mutation |
| Stage event text could exceed message column on long configurable labels | Medium | Stage names + full reason could exceed String(300) on PostgreSQL | Event message stores stage transition only; complete reason remains in JSON evidence and visible Case Story |
| Same-name staff workload merged incorrectly | Medium | Grouped by `display_name` rather than stable staff ID | Aggregate by `staff.id`, disambiguate duplicated names; regression test |
| Unwanted private API caching | Medium | No global cache policy on API responses | API replies send `Cache-Control: no-store`, plus `nosniff` and `Referrer-Policy` headers; HTTP test |
| Blocking JavaScript error alerts | Usability | `alert()` used for case update failures | Inline error region, simple field validation wording and preserved unsaved inputs; syntax-tested, **not browser-tested** |

## Files changed

Relative to the exact Milestone 01 ZIP: **16 original files modified, 8 new implementation/documentation files added, 0 original files removed**. Original 38 files are preserved.

**Backend**
- `backend/intakeflow/main.py` — validation, transaction rollback, evidence precision, update locking, security headers and serialization
- `backend/intakeflow/analytics.py` — stronger derived metrics, missing-value handling, workload IDs and rules-based decision queue
- `backend/intakeflow/attention.py` — shared stage age; unknown future timestamps
- `backend/intakeflow/models.py` — document reason consistency constraint
- `backend/intakeflow/time_metrics.py` — new shared UTC elapsed-time helper
- `backend/tests/test_milestone02.py` — new focused regression/analytical reconciliation tests; M01 tests preserved

**Database / scripts**
- `migrations/versions/8bd5912c0220_document_reason_consistency.py` — additive schema revision
- `sql/analytics_views.postgres.sql` — corrected SQL definitions; NOT PostgreSQL runtime-tested
- `scripts/http_live_smoke.py` — real HTTP journey against an isolated running app
- `scripts/verify_existing_db.py` — preflight blocks unknown/unversioned existing SQLite databases
- `scripts/start-local.ps1` — preflight and migrations before starting new/versioned demo databases

**Interface**
- `frontend/app.js`, `frontend/styles.css`, `frontend/index.html` — action text, normal-progress cases, decision queue, document status breakdown, meaningful case-story reason, inline errors, safer sign-out, accessibility refinements

**Documentation**
- `docs/ANALYTICS_DICTIONARY.md`, `docs/CLIENT_DISCOVERY_PACKAGE.md`, `docs/MANUAL_BROWSER_VERIFICATION.md`, `docs/M02_CHANGELOG.md`, `docs/QA_EVIDENCE.md`, `docs/PRIVACY_SECURITY.md`, `docs/UX_RESEARCH.md`, `README.md`

## Outstanding high-value risks

- **High — do not expose publicly:** Demo accounts/passwords, no distributed rate limiting, no account lifecycle/session revocation policy, no vulnerability review. Serve localhost only.
- **Medium:** PostgreSQL and concurrent-write integration unverified; single SQLite process is not proof of PG behavior.
- **Medium:** Browser blocked by `ERR_BLOCKED_BY_ADMINISTRATOR`. No live screenshots, keyboard, mobile or console evidence exists.
- **Medium:** Event history is append-only via API only; no DB-level append-only triggers or signed audit logs.
- **Medium:** Existing unversioned Milestone 01 SQLite demo databases are not automatically stamped/migrated. Keep a backup and review schema before manually stamping baseline; launcher intentionally fails closed.
- **Low:** npm registry DNS failure; React/TS migration not started. No WCAG conformance claim.

## Milestone 03 priority recommendation

1. On authorized Windows machine, deploy the **existing** archive in a new isolated folder, back up any unversioned M01 demo DB before migration, and perform the real Playwright/manual keyboard/mobile journey with genuine captures.
2. Exercise PostgreSQL migration, views and concurrent-case update behavior in a clean Docker Compose demo. Reconcile PG SQL outputs with the existing deterministic fixtures.
3. Conduct UNidex discovery and revise only labels, business rules and workflow assumptions that staff actually validate. Then incrementally migrate UI to React/TypeScript after installing and proving toolchain availability.
