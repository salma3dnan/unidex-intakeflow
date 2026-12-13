# UNidex × IntakeFlow — M09

This is the Arabic-first **UNidex** redesign of IntakeFlow using the product owner's original logo and mascot, installed in a separate Windows portfolio directory. The M08 backend, cases, analytics, student privacy and controlled publication are preserved.

Current local routes: `/` home, `/register` demo-only student creation, `/login` unified role-based login, `/student` own published record or truthful pending onboarding, `/staff` internal operations. New registrations are unlinked and require a staff administrator's explicit identity check to associate with existing cases.

Local Windows demo: from the M09 project folder, use `.venv\Scripts\python.exe -m alembic upgrade head` then `.venv\Scripts\python.exe -m uvicorn intakeflow.main:app --host 127.0.0.1 --port 8020` with `PYTHONPATH` set to `backend` and a **new** SQLite `DATABASE_URL`. Five migrations through `f90a2109c001`; never overwrite M08 databases.

Demo staff `demo.admin` / `<redacted-M09-demo-password>`; student `demo.student1` / `<redacted-M09-demo-password>`; demo invitation `<redacted-M09-shared-code>`. Only synthetic data. No email verification or production identity proof, no public deployment approval.

Refer to `docs/M09_DESIGN_RESEARCH_AND_DECISIONS.md`, `docs/M09_REGISTRATION_SECURITY.md`, `docs/M09_QA_EVIDENCE.md` and `docs/M09_REVIEW_AND_DEMO.md`.

---

## Historical M08 README
# IntakeFlow — Arabic-first student intake operations

**Milestone 06 — Pilot-acceptance audit and safer preview confirmation**  
**Status:** Tested synthetic prototype. **Not production-ready, not client-approved, not deployed to Windows in this milestone.**

IntakeFlow is a proposed product for education-consultancy staff and students, not a validated UNidex system. It retains the Departure Desk editorial visual identity and deliberately separates **internal staff records** from a **simple student-facing application view**. Everything shipped and seeded here is fictional.


## Milestone 06 — verified audit and handoff

The M05 application was **continued, not rebuilt**. In an isolated Linux environment, the original **66/66 backend tests** passed (one SQLite adapter deprecation warning in the baseline; the final ZIP rerun additionally surfaced a non-fatal Pydantic schema warning). Arabic/English static and rendering contracts passed **32/32**. New Node behavior harnesses verified the preview safety gate (a correctly rendered iframe for the same case/revision plus an explicit staff review checkbox is required by the UI) and five student-status wording scenarios. Python/JS parsing also passed. Four Alembic migrations ran on a disposable fresh SQLite DB, and a live localhost FastAPI HTTP journey passed, with student records hidden until publication, historical audit intact and analytics unchanged by publication.

**Two grounded UI corrections:**
1. The M05 publish button could unlock after requesting a preview even if the iframe had not finished rendering. M06 listens for a same-origin success event from the actual iframe, checks case/revision, then requires the editor to tick an explicit review confirmation. Errors and stale messages leave publishing unavailable. This is a *client-side safety step*, **not** a server-side attestation that a human read the preview. A technically authorized direct API caller can still publish with valid role/CSRF/revision; the policy for stronger attestation needs stakeholder approval.
2. A student now sees a neutral “pending verification” label if stage, next step or a requirement is unknown. The system no longer uses the blanket “no new action needed” badge in those incomplete states.

**Acceptance blockers:** The remote Windows device was offline, and prior container Chromium runs were blocked by an administrator. No successful new browser click, keyboard, mobile, screenshot or accessibility audit has been claimed. PostgreSQL binaries/containers were absent, so PostgreSQL migrations, analytics views and concurrency remain untested. UNidex has not provided approval or feedback. This remains synthetic-only and is **not ready for an unattended customer pilot**.

**New deliverables:**
- `docs/M06_CHROME_ACCEPTANCE.md`: seven genuine screenshot checkpoints and negative/keyboard tests
- `docs/M06_ARABIC_UX_AUDIT.md`: actual wording defects, fixes, and pending visual checks
- `docs/M06_UNIDEX_PARTNER_KIT_AR.md`: five-minute Arabic presentation, short feedback form and proposed success criteria
- `docs/M06_REQUIREMENTS_AND_ISSUES.md`: decisions/requirements register and prioritized issue log
- `scripts/preview_guard_m06.cjs`, `scripts/student_truthfulness_m06.cjs`: source-executing client logic checks (not visual tests)

**To verify:** run `scripts/verify-local.ps1` after local setup or the individual commands below. Browser automation is opt-in on a disposable, newly seeded DB only; it will change fictional case 1. To run it after the local server is up, install the test requirements, install Playwright Chromium and run `python scripts/publication_browser_smoke.py` after setting `INTAKEFLOW_DISPOSABLE_BROWSER_DB=1` in the test shell. Follow `docs/M06_CHROME_ACCEPTANCE.md` even if the automation passes, since an actual nontechnical user's comprehension still needs observation.

## The tested staff-to-student workflow

1. Staff signs in at `/` and opens a case in **طلبات الطلاب**.
2. Staff updates the **internal case** (document or stage) and opens **مكتب النشر / Publication Desk** from its Case Story.
3. Staff writes a **private bilingual draft**: stage, summary, next action, requirement statuses, optional publishable milestones. This is never visible to the student until an explicit release.
4. Staff saves and opens a preview page that reuses the **same student rendering module and CSS** as the actual student portal. The preview marks the date as not yet published.
5. Staff explicitly confirms publication. API validates role, ownership, CSRF, version and content consistency; it writes the student snapshot and an actor/timestamp/version audit record **in one transaction**.
6. Student signs in at `/student` and sees only that published snapshot in Arabic by default, or English via the language switcher.
7. Staff can publish a correction or **withdraw** a released update with a reason. Versions remain in the staff-only audit. A withdrawn update no longer displays its old content to students; the student sees a neutral review notice.

**No email, WhatsApp, SMS, upload, payments, student registration, AI predictions, or university/visa integrations.** Staff controls what is published; the software does not verify truthfulness of free-text claims.

## Credentials (synthetic demo, local use only)

| Experience | Username | Password | URL |
|---|---|---|---|
| Staff admin | `demo.admin` | `<redacted-M09-demo-password>` | `http://127.0.0.1:8008/` |
| Assigned staff | `demo.staff` | `<redacted-M09-demo-password>` | Same |
| Student 1 — published case | `demo.student1` | `<redacted-M09-demo-password>` | `http://127.0.0.1:8008/student` |
| Student 2 — partial/unknown | `demo.student2` | `<redacted-M09-demo-password>` | Same |
| Student 3 — no publication | `demo.student3` | `<redacted-M09-demo-password>` | Same |

The demo seed runs only if the relevant tables are empty. Credentials can be overridden via `DEMO_PASSWORD`, `DEMO_STAFF_PASSWORD` and the student password environment variables **before initial seeding only**. Never expose this demo beyond loopback or replace fictional data with real student records.

## Windows launch, without overwriting previous milestones

1. Extract **this ZIP** into a **new** `IntakeFlow_Milestone_06/IntakeFlow` folder. Do not replace your M04 folder or copy its `.db` over the new one.
2. If an older server still occupies port 8008, stop **that specific server** using `Ctrl+C` in its PowerShell window.
3. Open File Explorer in the new `IntakeFlow` folder; type `powershell` in the address bar and press Enter.
4. Run each command separately:

```powershell
Unblock-File -Path .\scripts\start-local.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\start-local.ps1
```

The launcher creates its own `.venv` and a fresh `backend/intakeflow_demo.db` if absent, runs a cautious schema preflight and applies **four additive Alembic migrations**. **It will refuse unknown/unversioned schemas.** Existing M04 databases should be backed up and upgraded **on a copy**; the M04→M05 migration preserves all existing publication data and creates explicit legacy-import audit entries rather than inventing staff approvals.

Wait for `Uvicorn running on http://127.0.0.1:8008`; keep PowerShell open while testing.

## Automated verification

```bash
# Run from project root after installing backend/requirements-dev.txt
PYTHONPATH=backend python -m pytest backend/tests -q
node scripts/locale_smoke.cjs
node scripts/render_locale_smoke.cjs
node scripts/student_locale_smoke.cjs
node scripts/publication_locale_smoke.cjs
node scripts/preview_guard_m06.cjs
node scripts/student_truthfulness_m06.cjs
node --check frontend/app.js
node --check frontend/publication-desk.js
node --check frontend/student.js
```

PowerShell: `$env:PYTHONPATH = (Join-Path (Get-Location) 'backend')` and use `.venv\Scripts\python.exe`. `scripts/verify-local.ps1` runs regression and language checks. **Browser verification scripts mutate synthetic records; run only against a new disposable database** and explicitly opt in. The isolated environment blocks Chromium with `ERR_BLOCKED_BY_ADMINISTRATOR`, so no real-browser screenshot is claimed in this ZIP. `scripts/publication_browser_smoke.py` contains the real-click, RTL/LTR, mobile and screenshot acceptance sequence for Windows.

For a real HTTP workflow check, start **a separate fresh synthetic server** on a different port and run `INTAKEFLOW_BASE_URL=http://127.0.0.1:<port> python scripts/publication_http_smoke.py`. This script modifies the synthetic case 1 and must **not** be run against any persistent or shared data.

## Architecture and analytical integrity

- **Python / FastAPI / Pydantic / SQLAlchemy / Alembic** backend; **SQLite for local demonstration**. PostgreSQL is configured but runtime integration has **not been verified**.
- **Vanilla JavaScript** staff and student clients, shared Arabic-first localization and a shared student DOM renderer used by Publication Desk previews. React/TypeScript migration is not yet done.
- `publication_drafts` contains editable, **staff-only** snapshots with revision checking.
- `publication_records` contains successive release, correction and withdrawal snapshots, with server-managed actor, UTC timestamp and per-case version. Original M04 snapshots are recorded as **legacy imports with unknown actor**, never fabricated approvals.
- Existing `student_publications` and its requirements/milestones remain the **single current public snapshot**. Student routes whitelist only explicitly permitted values and never expose internal events, delays, notes, metrics, drafts or audit actor information.
- Staff document and stage changes still emit `case_events` for analytics; **publication operations do not**. The BI counts and event export are verified unchanged by release/withdrawal operations.
- PostgreSQL-specific row-lock behavior needs real PostgreSQL verification. SQLite demo edits use an immediate write transaction and optimistic versions; both parallel draft and publish tests demonstrated one winner / one HTTP 409.

## Key files

- `backend/intakeflow/publication.py` — constrained bilingual content schema and shared public projection
- `backend/intakeflow/main.py` — staff/publication/student endpoints, ownership and CSRF checks
- `backend/intakeflow/models.py` — relational schema including private drafts and immutable-by-API audit rows
- `migrations/versions/d81a730fa2b5_publication_desk.py` — additive, legacy-safe migration
- `frontend/publication-desk.js` / `publication-desk-i18n.js` — staff release editor
- `frontend/publication-preview.html` / `publication-preview.js` — staff-only preview
- `frontend/student-view.js` — **same renderer** for actual student page and preview
- `frontend/student.js`, `frontend/student-i18n.js` — student portal and local language preference
- `backend/tests/test_publication_desk_m05.py` — authorization, CSRF, event/analytics integrity, rollback, concurrency, migration
- `scripts/publication_http_smoke.py`, `scripts/publication_browser_smoke.py` — acceptance procedures
- `docs/M05_IMPLEMENTATION.md`, `docs/M05_QA_EVIDENCE.md`, `docs/M05_CLIENT_WALKTHROUGH.md` — director handoff
- `samples/powerbi_synthetic_demo/` — existing validated synthetic data model (not generated from actual clients)

## Known limitations and boundaries

No UNidex interviews, acceptance tests, operational outcomes or user research have been claimed. Real-browser keyboard/focus/mobile acceptance and screenshots are pending, as is PostgreSQL execution. The system has no production identity management, per-field publication approval chain, confidential document-storage capability, external messaging, multilingual copy review, tamper-evident database ledger or admission/visa authority integration. Staff must manually confirm that each published statement is accurate. Do not use this prototype with real student information.

**Do not upload this repository publicly without explicit authorization.** Previous-milestone documentation remains under `docs/` for engineering traceability; this README and the M05 documents describe the current behavior.
