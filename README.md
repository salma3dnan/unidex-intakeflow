# UNidex × IntakeFlow

**An Arabic-first education-consultancy platform for students from Saudi Arabia and the Gulf who want to study in Malaysia.**
A public website to explore universities, study options and English-language centres; an enquiry flow; a student portal that shows
only staff-approved updates; and a staff workspace for enquiries, cases, publication and analytics.

> Status: **M11 — production-readiness candidate on branch `upgrade/m11` (not merged, not publicly launched).**
> `main` is M10. A separate M11 staging service is prepared on Render + Neon (free, synthetic data only).
> Start with [PRODUCTION_READINESS_REPORT.md](PRODUCTION_READINESS_REPORT.md) and [OWNER_ACTIONS_REQUIRED.md](OWNER_ACTIONS_REQUIRED.md).

**M11 additions**
- Programme database from official university documents: 337 programmes at 7 institutions, every value sourced and dated; unverified facts shown as *confirmation required* — see [DATA_COVERAGE_REPORT.md](DATA_COVERAGE_REPORT.md).
- Programme search, comparison, tuition comparison (MYR only, never converted), intake calendar, scholarships page, three-state eligibility (confirmed / possible / needs information) with reasons, saved items.
- Student journey: profile, personal recommendations, application requests to UNidex (never presented as an official university submission), messages, withdrawal; email verification, password reset, consents, self-service account deletion.
- Staff: application queue with scoping, research change proposals with four-eyes approval, Excel import/export, audit log, privacy-masked analytics, email outbox.
- Security: first-admin setup token, account-token hashing, no account enumeration, staging noindex, document uploads disabled and encrypted when enabled — see [SECURITY_AUDIT.md](SECURITY_AUDIT.md).
- Readiness documents: [TEST_REPORT.md](TEST_REPORT.md), [LAUNCH_CHECKLIST.md](LAUNCH_CHECKLIST.md), [PRODUCTION_DEPLOYMENT_GUIDE.md](PRODUCTION_DEPLOYMENT_GUIDE.md), [USER_ACCEPTANCE_TEST_PLAN.md](USER_ACCEPTANCE_TEST_PLAN.md).

| Arabic (default, RTL) | English (LTR) |
|---|---|
| ![Home page in Arabic](docs/screenshots/home-ar.png) | ![Universities page in English](docs/screenshots/universities-en.png) |

## Features

**Public website** (Arabic and English, mobile first)
- Home page: who UNidex helps, services, discovery entry points, five-step journey, a clear statement of what UNidex does and does not decide.
- **University discovery** – search and filter by institution type, state, study level and study area; shareable URLs; compare up to three institutions side by side; profile page per institution.
- **Study options** – institution × study area × level, with indicative durations.
- **English-language centres** with course types, locations and the EMGS student-pass age rule.
- **Services**, **Study in Malaysia guide** (9 stages, each saying who makes the official decision), **FAQ**, **privacy notice**.
- **Enquiry form** with accessible validation, a honeypot field, consent capture and rate limits. No document uploads.
- Catalogue facts are sourced from institutions' official websites and dated. **No fees, intakes, rankings, testimonials or partnerships are invented**; those are confirmed during consultation.

**Student portal**
- Sign-in through one page for students and staff (role-based routing, separate session cookies).
- Registration only with a **personal, single-use, email-bound invitation code** issued by an administrator.
- One plain-language status (*Under review*, *Awaiting information from you*, *In progress*), next step, requirements, timeline, guidance and help links.
- Students only ever see snapshots that staff explicitly published.

**Staff workspace**
- Daily briefing with overdue follow-ups, cases needing attention and **new enquiries**.
- **Enquiry inbox**: status tabs, assignment, internal notes, activity history, issue a portal invitation, admin-only erasure with a deletion log.
- **Student accounts**: pending accounts, identity-checked linking to a case (admin only), invitation list with revoke.
- Case management, Publication Desk (private draft → exact preview → explicit confirmation → audited release/correction/withdrawal) and analytics, all carried over from M09.

## Screenshots

Captured by the automated browser acceptance run on a demonstration server (fictional data).

| Student portal (Arabic) | Staff enquiry → case → invitation | Enquiry form, mobile |
|---|---|---|
| ![Student portal](docs/screenshots/student-portal-ar.png) | ![Staff workspace](docs/screenshots/staff-enquiry-invitation.png) | ![Contact form on a phone](docs/screenshots/contact-mobile-ar.png) |

## Technology

Python 3.13 · FastAPI · Pydantic · SQLAlchemy 2 · Alembic · PostgreSQL (SQLite for local demos) · vanilla JavaScript ·
self-hosted Alexandria and Tajawal fonts (SIL OFL) · Playwright + axe-core for browser and accessibility testing · GitHub Actions.

```
backend/intakeflow/   API (main.py), M10 routes (public_api.py), settings, security, catalogue, models
backend/tests/        pytest suite (M02–M11; set TEST_PG_URL to run it on PostgreSQL)
frontend/             public site (site/, generated *.html), student portal, staff workspace, brand assets, fonts, photos
migrations/           Alembic revisions (head d5e2b7c1a903; M11 revisions are reversible and rehearsed)
scripts/              build_pages.py, research/ (official-source research pipeline), acceptance and smoke tests, retention job, secret scan, Windows launchers
data/research/        sourced institution and programme research (batches, sources, progress)
sql/                  PostgreSQL analytics views
docs/                 M10 report, security, deployment, competitor analysis; history/ holds M01–M09 records
```

## Quick start (local demonstration)

Requirements: Python 3.12+ (3.13 recommended), optionally Node 20+ for the frontend checks.

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r backend/requirements-dev.txt
cp .env.example .env                                  # then edit: set SESSION_SECRET, DEMO_MODE=true, demo passwords
export PYTHONPATH=backend APP_ENV=development DEMO_MODE=true \
       DATABASE_URL=sqlite:///./backend/unidex_demo.db SESSION_SECRET=$(python -c "import secrets;print(secrets.token_urlsafe(48))")
python -m alembic upgrade head
python -m uvicorn intakeflow.main:app --host 127.0.0.1 --port 8040
```

Open <http://127.0.0.1:8040>. Demo accounts are `demo.admin`, `demo.staff`, `demo.student1`–`demo.student3`.
Their passwords come from `DEMO_*_PASSWORD` in your `.env`; if unset, random passwords are printed once in the server console.
**There are no default passwords in the code.**

Windows (PowerShell): `powershell -ExecutionPolicy RemoteSigned -File .\scripts\start-local.ps1` — it reads `.env`, creates `.venv`,
migrates a separate demo database and starts the server on port 8040 (older UNidex projects use 8008).

Docker (PostgreSQL + app): `cp .env.example .env`, set `POSTGRES_PASSWORD` and `SESSION_SECRET`, then `docker compose up --build`.

## Configuration

All configuration is through environment variables; see [`.env.example`](.env.example). Key rules:

| Variable | Purpose |
|---|---|
| `APP_ENV` | `development`, `test` or `production`. **Production refuses to start** without a strong `SESSION_SECRET`, `COOKIE_SECURE=true`, `ALLOWED_HOSTS`, PostgreSQL, and with demo mode or shared demo codes enabled. |
| `DEMO_MODE` | Seeds fictional data on an empty database. Off by default; refused in production. |
| `SESSION_SECRET` | Signs sessions and hashes invitation codes. |
| `ENABLE_INVITATION_REGISTRATION` | Personal invitation registration (default on). |
| `DEMO_INVITATION_CODE` | Optional shared code for demos only; no default. |

## Database and migrations

```bash
PYTHONPATH=backend DATABASE_URL=... python -m alembic upgrade head
psql "$DATABASE_URL_PSQL" -f sql/analytics_views.postgres.sql   # optional BI views (PostgreSQL)
```

Migrations are additive. The app never creates or upgrades a schema on start-up; it refuses unknown or out-of-date schemas.
**Back up before upgrading**, and test the upgrade on a copy first. M10 adds `a7c3e1d2b410` (enquiries, invitations, rate limits, deletion log).

## Testing

```bash
PYTHONPATH=backend python -m pytest backend/tests -q --cov=backend/intakeflow       # 108 tests
for s in locale_smoke render_locale_smoke student_locale_smoke publication_locale_smoke preview_guard_m06 student_truthfulness_m06; do node scripts/$s.cjs; done
python scripts/check_no_secrets.py
# Browser acceptance — ONLY against a fresh disposable demo database:
INTAKEFLOW_BASE_URL=http://127.0.0.1:8040 INTAKEFLOW_DISPOSABLE_BROWSER_DB=1 DEMO_PASSWORD=... DEMO_STUDENT_PASSWORD=... \
INTAKEFLOW_AXE=node_modules/axe-core/axe.min.js python scripts/m10_browser_acceptance.py
```

CI (`.github/workflows/ci.yml`) runs the test suite with coverage, the frontend checks, a secret scan, bandit, pip-audit,
PostgreSQL migrations with analytics views and live HTTP smoke tests, and the browser acceptance with axe-core.
Latest verified results are in [docs/M10_IMPLEMENTATION_REPORT.md](docs/M10_IMPLEMENTATION_REPORT.md).

## Editing website text and data

- Page copy lives in `scripts/build_pages.py` as `t(key, arabic, english)`; run `python scripts/build_pages.py` to regenerate `frontend/*.html` and `frontend/site/strings.js`.
- Institutions and English centres live in `backend/intakeflow/data/catalog.json`. Add only facts you can source, and update `last_checked`.
- Photos: `frontend/photos/` with `manifest.json` (used by the site) and `ASSET_MANIFEST.json` (source, photographer, licence).

## Security

See [docs/SECURITY.md](docs/SECURITY.md) for the security model, the M10 audit and how to report a vulnerability.
Highlights: Argon2 password hashing, HttpOnly SameSite=Strict cookies, CSRF tokens plus origin checks, strict Content-Security-Policy and
other security headers, database-backed rate limits for sign-in, registration and enquiries, role separation between staff and students,
no document uploads, retention job and audited deletion.

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). The app is container-ready (non-root image, health check, proxy headers) and must run
behind HTTPS with PostgreSQL. **It has not been deployed to a public URL yet.**

## Known limitations

- No email delivery: invitation codes are shown once to the administrator, who sends them by email manually. Email ownership is not verified automatically.
- No password reset flow yet; an administrator must help a student who forgets their password.
- Catalogue content is a curated starting set (15 institutions, 3 English centres). Fees, intakes and entry requirements are not published until UNidex supplies verified, dated figures.
- The privacy notice reflects how the software works; UNidex must review it legally before public launch.
- Usability testing with real students and staff has not been done.

## Brand assets

The UNidex logo and mascot in `frontend/brand/` are owned by UNidex and published here with UNidex's permission. They are **not**
covered by any open-source licence and may not be reused without UNidex's permission. Photographs are from Pexels under the
[Pexels License](https://www.pexels.com/license/); see `frontend/photos/ASSET_MANIFEST.json`. Fonts are under the SIL Open Font License (`frontend/fonts/`).
