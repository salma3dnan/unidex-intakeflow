# Milestone 03 — Engineering change record

**Source:** exact existing Milestone 02 archive; all 47 original files remain present in the revised build. Work performed in isolated `/mnt/data/intakeflow_m03_work/IntakeFlow`, not on user Windows device or other repositories.

## P1 fixes

| Issue / severity | Evidence | Change | Verification |
|---|---|---|---|
| High — SQLite startup silently creates unversioned schema | M02 `lifespan` called `Base.metadata.create_all` despite preflight version requirement | Removed implicit DDL; `startup_policy.assert_migrated` now rejects empty/unversioned/unknown/old schemas and checks Alembic head before any seeding | `test_milestone03`: fresh startup, explicit migration then startup, repeated startup preservation, unversioned, false-versioned and old revision |
| Medium — zero-workload staff omitted | Python Counter constructed only from active cases; PostgreSQL SQL view LEFT JOIN included zero-case staff | API now supplies staff scope explicitly and includes zero-case staff, disambiguated IDs, completed exclusion, and optional Unassigned bucket. SQL view updated for unassigned active cases | Python API vs independent SQL grouped-by-ID regression, including zero, duplicate names, completed and null-owner cases. **PostgreSQL runtime not verified** |
| Medium — local startup repeatedly installs full Playwright dev toolchain | M02 `start-local.ps1` used `requirements-dev.txt`; slow browser dependency was not needed for routine demo | Launcher installs runtime requirements only; separate `scripts/verify-local.ps1` installs test tools and runs tests/browser check | Script reviewed; **Windows execution not verified** because device offline |
| Low — modal may include hidden controls in focus trapping | JS selected all controls regardless of visibility | Focus trap filters nonrendered controls, redirects focus back inside dialog; skip-to-main hidden while signed out | JS syntax check; **keyboard behavior not browser-verified** |

## BI evidence

Added `backend/intakeflow/bi_export.py`, `scripts/export_powerbi.py`, documented star-grain CSVs and one decision-action output, and the synthetic sample dataset in `samples/powerbi_synthetic_demo/`. Added SQL reconciliation, unknown-duration and privacy-scope regression tests. No student aliases or private documents exported.

## Additional quality checks

- Fresh-file preflight → both Alembic migrations → versioned-file preflight succeeded in a disposable SQLite database.
- Real local HTTP smoke on port 8766 passed complete authentication, case edit, event logging, analytics, CSV and sign-out.
- Unversioned preflight was rejected (exit code 1) with identical before/after SQLite SHA256.
- Replacing Python `date` with ISO string in an existing independent SQLite SQL test removed one deprecated default-adapter warning. Final backend result: **37 passed, no warnings**.

## Deferred, not claimed

- Genuine Chromium interaction and screenshot capture: isolated Chromium navigation blocked at `page.goto()` by `ERR_BLOCKED_BY_ADMINISTRATOR` even though the local FastAPI health endpoint returns HTTP 200.
- PostgreSQL migrations/views/concurrency: no `postgres`, `initdb`, `psql`, or Docker executable available here.
- React/TypeScript migration, PBIX construction and actual UNidex requirements validation: deferred by directive.
- User's Windows machine: Desktop Commander device `Salma` returned Offline at latest check; no local paths/files were touched.

## Security note

M03's startup gate is deliberately fail-closed. The DB launcher still allows explicitly reviewed Alembic upgrades on known revisions. **Backup the M02 database before migrating a copy**; do not manually stamp an unversioned DB. A synthetic-only export code-pattern guard is NOT a sufficient safeguard for real customer data.
