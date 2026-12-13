# IntakeFlow QA execution evidence — Milestone 02, 20 Nov 2026

## Exact verified results

- Baseline, before M02 edits: `python -m pytest -q backend/tests` → **15 passed in 3.76s**.
- M02 expanded suite, final at time of handoff: `PYTHONPATH=backend pytest -q backend/tests` → **27 passed, 1 warning in 6.01s**. Warning: Python 3.13/sqlite3 deprecated date adapter (not a failing test).
- `node --check frontend/app.js` → **exit 0**; `python -m compileall -q backend/intakeflow` → **exit 0**.
- Fresh isolated SQLite: `DATABASE_URL=sqlite:////tmp/... PYTHONPATH=backend alembic upgrade head` → applied `594880aa8db5` then `8bd5912c0220`; `alembic current` → `8bd5912c0220 (head)`; checked 7 domain tables plus Alembic metadata and correction CHECK present.
- **Data-preserving upgrade:** isolated DB migrated to M01 revision, seeded with 7 cases / 28 events, upgraded to M02 and still contained **7 cases / 28 events**. A raw invalid `correction` + null reason update produced SQLite `IntegrityError` after migration.
- **Live HTTP network**: disposable isolated SQLite app on `127.0.0.1:8009` passed `python scripts/http_live_smoke.py --base http://127.0.0.1:8009`. Actual HTTP health → login → briefing → case correction resolved → new event → analytics recalculation → CSV export → logout; no browser or screenshots involved.
- The core deterministic test compares Python/API outputs with manually calculated counts and independent SQLite SQL aggregations for the 3-case fixture (`2026-11-21T00:30Z`). See [data dictionary](ANALYTICS_DICTIONARY.md).
- Access control tests use two roles and attempt cross-case ID manipulation, nested document IDs and nested task IDs. Returns checked: 403 or 404; exports, queues and briefing scoped to assigned records.
- Transaction rollback tests inject a database pre-flush failure into document, stage and task changes; case state and historical event count remain unchanged.

## Attempted but not verified

- Real Playwright browser test `python scripts/browser_smoke.py` was attempted again after UI refinements and failed on `page.goto('http://127.0.0.1:8008/')` with `net::ERR_BLOCKED_BY_ADMINISTRATOR`. Browser keyboard, visual responsive layouts, console and task workflow **not verified**. No actual screenshots created or claimed. See [manual protocol](MANUAL_BROWSER_VERIFICATION.md).
- Device `Salma` in Desktop Commander was **offline** during M02 audit. No changes to any Windows folders; no Windows deployment claim.
- `npm view vite version --fetch-timeout=3000 --fetch-retries=0` failed with `EAI_AGAIN` DNS; React/Vite/TypeScript tests and build not executed.
- Docker CLI and PostgreSQL server unavailable in isolated container. PostgreSQL views and row locking are code-reviewed, **not database-run**. No PostgreSQL test or production claim.
- Static syntax checks and database/API tests do **not** certify WCAG 2.2 AA or visual layout quality.

## Re-run commands

```bash
# Project root, Python dependencies installed:
PYTHONPATH=backend python -m pytest backend/tests -q
node --check frontend/app.js
PYTHONPATH=backend python -m compileall -q backend/intakeflow
# On isolated NEW SQLite db only:
DATABASE_URL=sqlite:////tmp/intakeflow-m2.db PYTHONPATH=backend alembic upgrade head
# Start disposable instance in separate terminal with above env:
PYTHONPATH=backend uvicorn intakeflow.main:app --host 127.0.0.1 --port 8009
python scripts/http_live_smoke.py --base http://127.0.0.1:8009
# Optional browser on authorized machine, after starting app on port 8008:
python scripts/browser_smoke.py
```

Any customer-specific observation requires a future client interview, consent and its own evidence. These synthetic numbers are not real operations data.

## Existing unversioned SQLite safeguard (independent destructive-operation check)

A disposable database created directly by Milestone 01 style `Base.metadata.create_all` (no Alembic version) was seeded with seven fictional cases. `python scripts/verify_existing_db.py` returned **exit 1**, reporting that automated stamp/migration is blocked; an independent query confirmed **7 cases remained**. No existing Windows database was inspected or changed.

**If an old local demo database triggers this safeguard:** stop the server, copy the `.db` file to a separate safe location, inspect the seven-table schema and compare with the original revision `594880aa8db5`. On a **disposable copy only**, after confirming it exactly matches the versioned Milestone 01 schema, an engineer can manually run `alembic stamp 594880aa8db5` then `alembic upgrade head`. Re-run the tests on the copy and check row counts before deciding whether an original needs migration. Never stamp an unknown schema or reset an occupied database to bypass the check.
