# Milestone 03 QA evidence — 20 November 2026

**Scope:** isolated copy of exact M02 archive at `/mnt/data/intakeflow_m03_work/IntakeFlow`. All original files retained. No changes to Windows or other portfolio repositories.

## Actually executed

| Command / exercise | Observed outcome |
|---|---|
| `python -m pytest backend/tests -q` on M02 before edits | **27 passed, 1 warning, 6.41 s** |
| `python -m pytest backend/tests -q` after migration, workload and export edits | **37 passed in 9.14 s, no warnings** |
| `node --check frontend/app.js` | exit 0, no JS syntax errors |
| `python -m compileall -q backend/intakeflow scripts` | exit 0 |
| Fresh SQLite Alembic migration | both revisions applied: `594880aa8db5` and `8bd5912c0220` |
| Startup schema safety tests | uninitialized, unversioned, fake-revision, old revision refused; repeat startup preserved 7 cases and history |
| Workload API versus independent SQL | zero-case staff, null-assignee cases, duplicate display names (separate IDs), completed-case exclusion, staff-only visibility matched |
| BI extract versus independent SQL | seven case rows, eight stage rows, two staff, 115 date rows, seven follow-ups, 13 document rows, two historical exits, one correction event and four evidence-linked proposed actions |
| Synthetic-only extract security checks | refuse non-demo IDs and overwrites, omit student aliases/passwords, preserve missing stage duration as unknown |
| Local FastAPI `/api/health` on port 8765 | HTTP 200 with `{"status":"ok","demo_mode":true,"database":"sqlite"}` |
| `python scripts/verify_existing_db.py` on a new SQLite target, then `python -m alembic upgrade head`, then preflight again | First reported fresh; migrations applied both revisions; second reported `8bd5912c0220` |
| `python scripts/http_live_smoke.py --base http://127.0.0.1:8766` against fresh DB and server | `PASS HTTP: health → login → briefing → case → status change → new event → analytics → CSV → logout`; no-store and alias privacy check passed |
| Legacy/unversioned SQLite preflight with one existing case | Return code 1, clear BLOCKED message; before/after SHA256 identical |
| Local HTTP API operations on disposable synthetic sample | login 200, document update 200, stage update 200, correction event 200, second stage update 200, task completion 200; events export showed 33 recorded events |

**Warning resolved:** the M02 independent SQLite query now binds the local day as an ISO date string, eliminating the default Python 3.13 sqlite3 date-adapter deprecation warning without changing the comparison semantics.

## Browser attempt — blocker, not a pass

After a local health endpoint returned HTTP 200 on `127.0.0.1:8765`, executed:

```bash
INTAKEFLOW_BASE_URL=http://127.0.0.1:8765 python scripts/browser_smoke.py
```

Playwright launched Chromium, then `page.goto(BASE, wait_until='networkidle')` raised:

`playwright._impl._errors.Error: Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR at http://127.0.0.1:8765/`

**No UX task completion, console-clean verdict, mobile overflow pass, modal keyboard pass, screenshots, or real-user usability outcome is claimed.** The smoke script has additional focus trapping and sign-out checks for Windows; those additions were syntax-checked but not browser-tested here. The `screenshots/` directory contains no genuine application captures.

## PostgreSQL and Power BI environment limits

`postgres`, `pg_ctl`, `initdb`, `psql` and `docker` executables were not available. PostgreSQL migrations/views/concurrency were **not executed**. The `v_staff_workload` SQL was updated to include an optional `Unassigned` row when an active unassigned case exists; Python/API + SQLite SQL equivalence was tested, but PostgreSQL equivalence remains a release blocker.

Power BI Desktop is unavailable in the isolated Linux environment. The source CSVs/data model were created and SQL-validated, but **no PBIX, DAX report, Power BI visuals, or compatibility import test was performed**.

Desktop Commander `Salma` was reported **Offline** when checked before and after implementation. The user's earlier screenshot showing a running M02 server establishes only the user's M02 Windows environment, not M03 installation. No authorized Windows copy occurred in this milestone.

## Reproduction: local Windows synthetic demo

1. **Stop M02 with Ctrl+C only if you need to free port 8008.** Keep its folder and DB unchanged. Extract M03 into a separate folder, e.g. `<portfolio folder>\IntakeFlow-M03` **only after confirming that target is unused**. Do not overwrite an existing IntakeFlow directory.
2. Open File Explorer in the extracted `IntakeFlow` folder; type `powershell` in its address bar. If Windows marks the known script as downloaded, run `Unblock-File -Path .\\scripts\\start-local.ps1` (only on this trusted project).
3. Run `powershell -ExecutionPolicy RemoteSigned -File .\\scripts\\start-local.ps1`. This creates an isolated `.venv`, installs **runtime** dependencies, runs DB preflight, applies Alembic and starts Uvicorn on `http://127.0.0.1:8008`.
4. Use `demo.admin` / `<demo password from your local .env>` on the fresh synthetic demo. Never use real student data. M03's default fresh database does not automatically contain M02 edits. **To transfer old M02 edits, stop both servers, back up both databases, then copy the M02 versioned `.db` to the same relative path in the M03 folder before launching M03.** Never copy a live SQLite DB (WAL files may make the copy inconsistent).
5. For verification, keep the server running and open a **second** PowerShell tab in M03 root. Run `Unblock-File -Path .\\scripts\\verify-local.ps1` if Windows blocked the known script, then `powershell -ExecutionPolicy RemoteSigned -File .\\scripts\\verify-local.ps1`. This installs pytest/Playwright, runs backend tests, installs Chromium, and runs the browser smoke. Capture actual screenshots only if the test completes; check logs and DevTools.
6. Use the five-scenario [`USABILITY_FIVE_CASES_M03.md`](USABILITY_FIVE_CASES_M03.md) with nontechnical volunteers. Document real observations separately; do not mark acceptance before executing.

**If DB preflight says BLOCKED**, leave the database unchanged; inspect and backup before any migration. Never stamp an unknown legacy schema as a shortcut. If PowerShell 8008 is occupied, close only the known IntakeFlow process instead of killing unrelated applications.
