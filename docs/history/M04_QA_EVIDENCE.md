# M04 QA evidence — executed 2026-11-20

**Test basis:** Existing `intakeflow_m03_arabic_work/IntakeFlow`, copied and incrementally extended in isolated `/mnt/data/intakeflow_m04_work/IntakeFlow` (source preserving all previous files).

## Commands, results and limitations

| Command / operation | Observed result |
|---|---|
| `PYTHONPATH=backend python -m pytest backend/tests -q` | **54 passed in 23.21s**, no warnings in last run |
| `node scripts/locale_smoke.cjs` | **12/12** staff locale contracts passed |
| `node scripts/render_locale_smoke.cjs` | **6/6** existing staff view/template contracts passed |
| `node scripts/student_locale_smoke.cjs` | **8/8** student static/localization contracts passed |
| `node --check frontend/app.js`, `node --check frontend/student.js`, `node --check frontend/student-i18n.js` | All passed |
| Python `compileall` for backend/migrations/student smoke scripts | Passed |
| Fresh SQLite target `m04_browser.db`: `alembic upgrade head` | Applied `594880aa8db5 → 8bd5912c0220 → c43f0a20d4e1`, no error |
| `curl http://127.0.0.1:8013/api/health` | `200 OK`, `{status:ok,demo_mode:true,database:sqlite}` |
| `python scripts/http_live_smoke.py --base http://127.0.0.1:8013` | PASS: staff HTTP login/briefing/document change/history/analytics/CSV/logout; export omits names |
| `INTAKEFLOW_BASE_URL=http://127.0.0.1:8013 python scripts/student_http_smoke.py` | PASS: three synthetic student accounts, separate staff login, published/unpublished, 404 on changed case ID, CSRF signout |
| `INTAKEFLOW_BASE_URL=http://127.0.0.1:8013 python scripts/student_browser_smoke.py` | **BLOCKED**: Chromium navigation `net::ERR_BLOCKED_BY_ADMINISTRATOR` at `/student` |
| `INTAKEFLOW_BASE_URL=http://127.0.0.1:8013 python scripts/browser_smoke.py` | **BLOCKED**: same Chromium navigation policy at `/` |
| Desktop Commander device check | Windows device `Salma` reported **Offline**; no Windows deployment performed |

## Security and migration regressions

Automated tests include student/staff identity isolation, cookie and CSRF checks, wrong login, direct changed-ID cross-student attempts, unpublished and revoked publication, internal staff edits not automatically exposed, allowlist response structure, missing/unknown status and undated milestone, SQL requirement status constraint, repeat startup idempotency and additive migration of a previously versioned M03 database preserving **seven cases and 28 events** (including an edited program field). Existing staff test suite is retained; the 54-test total includes old and new tests.

## Browser and mobile acceptance explicitly not verified

There are **no genuine screenshots**. Static markup uses `lang=ar`, `dir=rtl`; English/Arabic toggles and date format are checked in Node. The planned Playwright workflow includes screen captures at 1366px desktop and 390px mobile, checking errors, overflow and language switching, but its execution was blocked before rendering. Neither visible quality, keyboard behavior, focus order, screen-reader behavior, nor responsive scrolling is claimed as passed.

## Non-claims

No PostgreSQL runtime test, deployed HTTPS, penetration test, customer interview or approval, real data, approved staff publishing workflow or production-readiness claim. Student publication snapshots are synthetic educational examples, not actual UNidex communications or decisions.
