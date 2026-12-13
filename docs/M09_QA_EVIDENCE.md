# Milestone 09 — Final engineering and Windows acceptance evidence

Date: 21 November 2026 (Malaysia local). All student details are explicitly synthetic. UNidex has not approved the proposed workflow or validated operational outcomes.

## Source preservation and identity

- M08 original remained unchanged at `<portfolio folder>\05-IntakeFlow-M08-UX\IntakeFlow`.
- M09 isolated working directory: `<portfolio folder>\06-UNidex-IntakeFlow-M09\IntakeFlow`.
- Mandatory original user-supplied logo and 3D mascot, unaltered, copied from user brand source ZIP. No substitute logo was generated. Mascot only appears on welcome.
- No public deployment, no GitHub push, no real student information.

## Automated regression

- Isolated sandbox: `PYTHONPATH=backend pytest backend/tests -q --disable-warnings` → **72 passed, 1 warning in 30.18s**.
- Re-extracted source ZIP: same command → **72 passed, 2 warnings in 29.96s**.
- Windows project: `.venv\Scripts\python.exe -m pytest backend\tests -q` with `PYTHONPATH=backend` → **72 passed, 2 warnings in 76.04s**. Warnings: FastAPI/Starlette HTTPX testing adapter deprecation and Python/SQLite datetime adapter deprecation.
- Node syntax checked on `frontend/unidex.js`, `frontend/student.js`, `frontend/student-view.js`, `frontend/app.js`.
- `node scripts/locale_smoke.cjs` → **12/12**; `node scripts/publication_locale_smoke.cjs` → **6/6**; `node scripts/student_locale_smoke.cjs` → **9/9**; `node scripts/render_locale_smoke.cjs` → **6/6**; `node scripts/preview_guard_m06.cjs` → passed; `node scripts/student_truthfulness_m06.cjs` → five status scenarios passed.

## SQLite and PostgreSQL migrations

- Brand-new SQLite: all **five** Alembic revisions applied to `f90a2109c001`.
- Migrated a **SQLite backup** of the M08 partner demonstration, preserving **7 cases, 28 case events, 3 student accounts, 2 publication records, 2 current student publications**; M08 original DB SHA256 unchanged.
- On Windows isolated PostgreSQL 18 port `55433`, ran all five Alembic upgrades through `f90a2109c001` without error, then created seven documented PostgreSQL analytical views (`CREATE VIEW` ×7).
- Actual PostgreSQL live HTTP: `/api/health` 200, real registration 201, duplicate registration 409, role-based staff/student login, no auto-linked case, pending onboard state, cross-case 404, staff-only briefing and student/staff separation. No real student data.
- PostgreSQL cluster is localhost-only, temporary trust-auth for testing, **stopped after testing**; normal PostgreSQL server and other databases were not changed.

## Real Windows Chrome browser acceptance

- Real installed Chrome (not a generated mockup), script `<portfolio folder>\06-UNidex-IntakeFlow-M09\m09_chrome_acceptance.py` → **passed** in 13.45 seconds.
- Steps verified: original logo and mascot actually loaded; Arabic welcome and both working actions; English switching LTR; Arabic registration input → actual success; new student login and accurate pending onboarding; existing student own published case; staff login and briefing; private draft save → preview → explicit publish; student sees published update; 390px and 360px mobile with no document overflow; zero unhandled JavaScript exceptions.
- Created 16 genuine screenshots in `<portfolio folder>\06-UNidex-IntakeFlow-M09\genuine_chrome`.
- Additional Chrome keyboard/layout script `m09_accessibility.py` → **passed**: keyboard skip-to-content, Arabic form validation focuses error and preserves values, English switch preserves input values, invalid-login error visible, 360/390/768/1366 with no horizontal overflow or JS exceptions. Actual loaded browser font faces included `Alexandria` and `Tajawal`.

## Security boundaries and limitations

- Registration is local-demo-only with a visibly shared invitation string and no email verification. It is **not suitable for public registration**; no claim of successful real delivery or identity verification.
- New students are never linked automatically to existing application cases. Admin-only manual case linking requires explicit evidence, CSRF and audit. Publishing internal changes still requires authorized staff review.
- Per-IP rate limiting is in-memory in a single demonstration process, not distributed abuse protection. Production requires verified email/contact ownership, robust rate limits, secure hosting/storage, consent/retention policy and independent security review.
- User interviews, stakeholder approval, outcomes and real workload improvements **not conducted**. Manual accessibility assessment by humans and screen-reader acceptance remain pending. Read-only staff account linking GUI not in scope; admin API tested.

## Visual acceptance status

The two proposed directions are documented in `docs/M09_DESIGN_RESEARCH_AND_DECISIONS.md`. The implemented direction is **UNidex Service Counter** — original user logo, blue-white operational surfaces, purposeful yellow accent, Alexandria headings and Tajawal body, with a single welcome mascot. Browser inspection found clear hierarchy and no horizontal overflow at tested sizes. That does not establish acceptance by UNidex staff or families; human testing is still required.