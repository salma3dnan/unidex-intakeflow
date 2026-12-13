# Milestone 05 QA evidence — verified vs pending

**Source:** existing Milestone 04 ZIP extracted to a new isolated directory (`/mnt/data/intakeflow_m05_work/IntakeFlow`), then updated in place. All M04 file paths retained; no prior project folder touched. The Windows Desktop Commander device **Salma** was checked and was offline. No Windows installation is claimed.

## Exact verified runs (isolated Linux container)

| Verification | Command / method | Actual result |
|---|---|---|
| Existing M04 baseline | `PYTHONPATH=backend python -m pytest backend/tests -q` before edits | `54 passed in 21.72s` |
| Final backend suite | `PYTHONPATH=backend python -m pytest backend/tests -q` | **`66 passed, 1 warning in 29.90s`** |
| Staff locale | `node scripts/locale_smoke.cjs` | `12/12` contracts passed |
| Staff rendered locale | `node scripts/render_locale_smoke.cjs` | `6/6` contracts passed |
| Student locale | `node scripts/student_locale_smoke.cjs` | `8/8` contracts passed |
| Publication Desk language/template | `node scripts/publication_locale_smoke.cjs` | `6/6` checks passed |
| JavaScript parser | `node --check frontend/*.js` run separately per file | All newly added/updated JS files parsed |
| Fresh migrated DB | `DATABASE_URL=sqlite:////tmp/intakeflow_m05_live_20261120.sqlite PYTHONPATH=backend python -m alembic upgrade head` | Successfully executed all four migrations to `d81a730fa2b5` |
| Real HTTP on running FastAPI | `INTAKEFLOW_BASE_URL=http://127.0.0.1:18009 python scripts/publication_http_smoke.py` | **PASS**; server started, `/api/health` 200, and complete staff→student flow passed |
| Browser interaction | `INTAKEFLOW_BASE_URL=http://127.0.0.1:18009 python scripts/publication_browser_smoke.py` | **BLOCKED** on first navigation: `Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR` |

The sole Pytest warning is from the Python 3.12+ default SQLite datetime adapter in a test that explicitly creates an older M04 synthetic database before migration; it does not indicate test failure. There is **no claim of browser click, accessibility, screenshot, viewport or console acceptance**.

## High-value regressions and evidence

- **Privacy boundary:** Student credentials cannot call staff publication routes. Staff credentials cannot sign in as student. A staff member outside the case's assignment gets 403 for read, draft and publish. Changing case IDs cannot bypass ownership. Student responses contain the whitelisted public application schema, not internal notes, draft payloads, actor IDs, staff metrics, private event types or withdrawal reasons.
- **CSRF and origin:** missing/wrong CSRF and foreign Origin return 403 on mutations. The browser cookies are separate (`intakeflow_session` vs `intakeflow_student_session`).
- **Draft isolation:** after an internal document change and draft save, the student sees exactly the previous release; no automatic publication.
- **Preview parity:** server preview and published student API use the same DTO constructor; the staff preview page and student portal use identical `student-view.js`, `student.css` and `student-i18n.js`. Live DOM layout acceptance is pending.
- **Audit trail:** release increments `(case_id,version)`, stores actor ID and UTC timestamp; correction preserves prior release; withdrawal retains a version/reason while removing public content from student responses. Existing M04 baseline copies become `legacy_import` with null actor, never impersonating a reviewer.
- **Analytics:** full `/api/analytics/overview` JSON and `/api/analytics/events.csv` bytes are identical before/after public release. A publication adds no `case_events` and cannot fabricate a stage transition. Internal case changes may legitimately alter the analytics before publication.
- **Rollback:** injected failed commit leaves private draft, student snapshot and audit unchanged.
- **Concurrency — actual two-client SQLite tests:** two simultaneous draft creations returned HTTP **200 + 409**; two simultaneous release requests returned **200 + 409** with exactly one new version. During development this test exposed an unhandled SQLite unique-key crash, which was fixed by obtaining an immediate SQLite write lock before reading mutable case state. PostgreSQL uses a row lock in code but runtime behavior is **not verified**.
- **Upgrade preservation:** prior-version M04 synthetic database was upgraded without losing existing case/event rows or the already published student snapshot. A new history record was marked `legacy_import`; startup twice did not add extra audit records. Unknown/unversioned databases still fail closed via the M03 preflight.
- **Arabic/English:** translation catalogs and template checks passed; Arabic-first RTL and English LTR are asserted at code/template level. Actual rendered direction, keyboard behavior, mixed-script wrapping, overflow and mobile form use remain unverified due to Chromium block.

## Execution blockers and remaining defects

1. **Real browser acceptance — BLOCKED:** container Chromium navigation denied by administrator; screen captures were not generated. Windows device offline from remote MCP. Use `scripts/publication_browser_smoke.py` against a **fresh disposable synthetic database**, or follow the documented manual sequence and record genuine captures.
2. **PostgreSQL — PENDING:** no `docker`, `psql` or `pg_isready` executables available in the isolated runtime. Migration/view/concurrency behavior must be executed in a PostgreSQL instance before deployment claims.
3. **Real Arabic user testing — PENDING:** no stakeholder interviews or nontechnical student/staff usability sessions have been conducted; all terminology is proposed.
4. **Security hardening — PENDING:** demo credentials, local development signing key fallback, no production onboarding, no tamper-evident release store, no external identity verification. Never use with real student records.
5. **Editorial review — PENDING:** the system requires staff to judge truthfulness of bilingual updates; there is no multi-approver workflow or independent validation of institution/visa claims.
6. **React migration and actual PBIX — NOT IMPLEMENTED:** preserved existing functional vanilla JS and synthetic BI exports, did not add unrelated new capabilities.

## Windows acceptance procedure (manual or automated)

1. Extract M05 into a separate folder; stop only the old IntakeFlow server occupying port 8008. Do not overwrite or copy over old DBs.
2. Use `scripts/start-local.ps1` to migrate and launch a **new synthetic DB**.
3. Open `/` and verify Arabic RTL staff login, invalid credentials, accessible keyboard focus and case book. Enter a synthetic case, change a document internally, and verify a separate student session still sees its older published snapshot.
4. Open Publication Desk. Edit bilingual text and requirements; intentionally submit an inconsistent `action_required` combination and confirm a helpful error without losing inputs. Save, preview, and check the preview's student layout in Arabic and English.
5. Explicitly publish, verify student `/student` changes only after publication, verify English switch and persistence, check mobile 390px layout and no horizontal overflow, inspect browser console, and capture **real screenshots**.
6. Test correction and withdrawal with new version and staff-only audit. After withdrawal, confirm student receives a neutral review notice (not old content). Confirm original internal analytics and CSV export do not change from the publication action.
7. Record actual width, browser version, focus path, screenshots, errors and participant comprehension. Do **not** use the scripted browser smoke on persistent M04/M05 data; it edits synthetic case 1.

**No screenshot files are provided for M05 because browser verification did not succeed.**
