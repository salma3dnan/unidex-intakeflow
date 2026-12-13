# IntakeFlow M06 — Execution evidence, limitations and acceptance status

**Source:** exact `IntakeFlow_Milestone_05_Publication_Desk.zip` (107 entries), extracted into an isolated M06 copy; archive CRC verified before edits. No files on the offline Windows device or in unrelated projects were changed. No public GitHub repository was created.

## Executed checks (isolated Linux runtime)

| Test | Exact command / setting | Observed outcome |
|---|---|---|
| Existing backend regressions | `PYTHONPATH=backend python -m pytest backend/tests -q` | **66 passed, 1 warning in 28.59s**. Single warning: SQLAlchemy / Python 3.12+ SQLite default datetime adapter deprecation in the test that upgrades a synthetic older schema. |
| Staff base localization | `node scripts/locale_smoke.cjs` | **12/12 PASS** |
| Staff rendered templates | `node scripts/render_locale_smoke.cjs` | **6/6 PASS** |
| Student localization | `node scripts/student_locale_smoke.cjs` | **8/8 PASS** |
| Publication Desk localization | `node scripts/publication_locale_smoke.cjs` | **6/6 PASS** (M06 added the VM event listener stub needed to load the updated module) |
| M06 preview guard | `node scripts/preview_guard_m06.cjs` | **3 PASS groups**: no publish without rendered preview + check; wrong origin/window/case/revision and iframe failure rejected; explicit reviewed release can be dispatched |
| M06 student-status wording | `node scripts/student_truthfulness_m06.cjs` | **5 scenarios PASS** (known state, unknown stage, unknown next step, unknown requirement, action required). This executes the actual student DOM renderer with minimal DOM primitives, not Chrome. |
| Syntax / compilation | `for f in frontend/*.js; do node --check "$f"; done` and `python -m compileall -q backend scripts` | **PASS**; Python browser-script compilation is not browser execution |
| Fresh SQLite schema | `DATABASE_URL=sqlite:////tmp/intakeflow_m06_acceptance.XXXXXX/acceptance.sqlite PYTHONPATH=backend python -m alembic upgrade head` | **Four migrations applied**, exact head `d81a730fa2b5`; `cases` table exists |
| Local running API | `PYTHONPATH=backend DATABASE_URL=... python -m uvicorn intakeflow.main:app --host 127.0.0.1 --port 18106` and `/api/health` | `200 OK`, `demo_mode=true`, `database=sqlite` |
| Complete staff→student live HTTP | `INTAKEFLOW_BASE_URL=http://127.0.0.1:18106 python scripts/publication_http_smoke.py` | **PASS:** login → internal update not leaked → draft → preview API → release → student sees change → analytics and event CSV unchanged → audit → logout |
| Windows device access | Desktop Commander `list_devices` | `Salma`: **Offline**, last seen 7h prior to audit |
| PostgreSQL environment audit | checked `docker`, `podman`, `psql`, `pg_ctl`, `initdb`, `postgres`, `pg_isready` | None available; **no PostgreSQL server/migration/view/concurrency runtime test** |

**Extracted-archive retests:** One extracted ZIP run returned **66 passed, 2 warnings in 26.90s** (SQLite adapter warning plus a non-fatal Pydantic `UnsupportedFieldAttributeWarning` during concurrent-draft testing). The **latest final ZIP retest** returned **66 passed, 1 warning in 26.31s** (SQLite adapter only). Both run results are disclosed; neither warning is a test failure. CRC and SHA256 manifest checks passed.

**Why no browser retest:** previous repeated attempts with the same container Chromium failed at first navigation with `net::ERR_BLOCKED_BY_ADMINISTRATOR`; neither the user device connection nor the policy has changed. Per M06 directive, we did **not** repeat the blocked procedure without a meaningful environment change. There are **no M06 real-browser screenshots** or accepted responsive/keyboard outcomes.

## Evidence-backed changes

1. `frontend/publication-desk.js` and `frontend/publication-preview.js`: a preview is not marked ready when the HTTP request merely finishes. The child frame sends a same-origin success message **after** rendering. The parent validates sender, origin, case ID and saved revision, and requires a separate explicit reviewer checkbox before enabling the publish button. Load errors, missing messages, revisions from other drafts and unsaved changes keep the publish action disabled. The backend continues to enforce role, CSRF, ownership, published-content validation and optimistic version checks. **No claim of server-side preview attestation** is made.
2. `frontend/student-view.js`: if a student-facing next step/stage/requirement remains unknown, the badge communicates “pending verification” rather than generic reassurance based solely on a false `action_required` flag.
3. `frontend/publication-desk-i18n.js` and `frontend/styles.css`: bilingual review labels and visible checkbox/focus styles; no aesthetic redesign.
4. `scripts/publication_browser_smoke.py`: optional Windows exercise updated for the confirmation checkbox and additional genuine captures; **compiled, not executed successfully**.
5. `scripts/verify-local.ps1`: both M06 Node checks included in local non-browser checks.

## Acceptance status

- **VERIFIED:** baseline backend security, publishing and analytics tests on SQLite; fresh SQLite migrations; real HTTP server workflow; language/rendering contracts; M06 Node gate and status wording tests; ZIP verification upon final packaging.
- **REPORTED/PREVIOUS:** earlier user screenshot shows M03 local Windows server and English login; it does **not** verify the M06 Arabic publishing flow.
- **BLOCKED:** desktop/mobile Chrome rendering, real keyboard/screen reader checks, screenshots; PostgreSQL runtime/SQL views/concurrency; physical Windows deployment.
- **NOT IMPLEMENTED:** real student identity verification; institutional truth checks; real messages; multi-approver publication; production secrets/policy; payments; registration; analytics claims based on actual client records.

## Release recommendation

**Not yet ready for an unsupervised synthetic-data customer pilot.** Suitable for a *facilitated, local, synthetic demonstration* once the seven Chrome checkpoints in `docs/M06_CHROME_ACCEPTANCE.md` are passed on Windows. PostgreSQL, security and customer-data agreements remain additional gates before any real-data/production pilot. No approval or measured benefit from UNidex has been represented.


## Fresh acceptance re-verification — 21 November 2026 (isolated environment)

The Milestone 05 baseline was rerun from the preserved M05 working tree: `PYTHONPATH=backend python -m pytest backend/tests -q` → **66 passed, 1 warning in 28.08s**. The M06 working tree was rerun with the same command → **66 passed, 1 warning in 28.71s**. Node localization checks returned 12/12, 8/8, 6/6, and 6/6; both additional M06 behavioral checks passed.

The candidate M06 ZIP was **extracted into a new independent folder** `/mnt/data/intakeflow_m06_director_verified/IntakeFlow` and tested again: **66 passed, 1 warning in 29.58s**. ZIP CRC was good, and all **114** listed SHA256 file digests matched `PROJECT_MANIFEST_M06.txt`. The only Python warning was the existing SQLAlchemy/SQLite datetime adapter deprecation.

From this extracted copy, `DATABASE_URL=sqlite:////tmp/.../live.sqlite PYTHONPATH=backend python -m alembic upgrade head` applied exactly **four SQLite migrations** and returned `d81a730fa2b5 (head)` on `alembic current`. A Uvicorn server on `127.0.0.1:18116` returned `/api/health` **200** with `demo_mode=true`, `database=sqlite`. `INTAKEFLOW_BASE_URL=http://127.0.0.1:18116 python scripts/publication_http_smoke.py` returned **PASS** for internal update → private draft → preview API → release → student sees published status → analytics/event CSV unchanged → audit → logout. This smoke does **not** replace browser UI acceptance.

All frontend JavaScript files passed `node --check`, `python -m compileall -q backend scripts` passed, and the M06 preview guard and student-status rendering behavioral checks passed again from the extracted copy. PostgreSQL binaries and Docker/Podman were unavailable. Desktop Commander still reported **Salma offline**. As instructed, the previously blocked Chromium attempt was not repeated unchanged. **No new browser screenshots exist.**
