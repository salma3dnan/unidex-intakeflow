# M04 Engineering handoff — Arabic Student Experience (proposed, synthetic)

## Project status

- **Staff workspace:** unchanged route `/`, original backend and analytical workflows retained.
- **Student experience:** separate route `/student`, mobile-first Arabic initial locale; English switch shares `frontend/i18n.js` preference and formatting. It is **not** a production/student-approved workflow.
- **Windows device:** Remote Desktop Commander device `Salma` reported offline during development. No authorized Windows files were modified, no remote browser verification claimed.
- **Browser evidence:** Chromium available in isolated container but navigation to both `/` and `/student` blocked before rendering with `net::ERR_BLOCKED_BY_ADMINISTRATOR`. No screenshots produced and no visual/keyboard/mobile acceptance claimed.

## Implemented journey

`Student login → own published snapshot → stage + action required → requirements → approved timeline → language switch → logout`.

Student UI deliberately contains no charts, internal stage timings, staff workload, internal case history, private correction assessments, or raw document contents. It presents publication time, careful status language, and explicit absence of approval/visa claims. Unpublished accounts receive a neutral message; missing dates/stages stay unknown.

## Security boundary (implemented)

- Student identities in `student_accounts`, distinct from staff identities.
- Student cookie `intakeflow_student_session` uses a separate serializer salt from staff cookie, HttpOnly + SameSite Strict. `COOKIE_SECURE=true` is needed for HTTPS; local demo defaults false.
- Dedicated student signin/me/overview/case/logout endpoints; server derives owned case ID from authenticated student. A changed case ID always returns 404 when not owned; unpublished own cases also return 404 in direct case endpoint.
- Student-only serialized **allowlist** from `student_publications`, `student_public_requirements`, and `student_public_milestones`. Internal `Case`, `CaseEvent`, follow-up, partner, staff and metrics records are never serialized in student API responses.
- Publication requires `published = true` **and** a non-null published timestamp. Changes to internal stages or documents do **not** publish to students.
- Student signout requires CSRF and same-origin validation; distinct auth realms prevent a staff-only cookie from granting student rights.
- Passwords use Argon2; demo accounts seeded only when `seed_demo` is enabled. Do not use real data or run this publicly. No rate limiting, MFA, tenant separation, secure deployment, or student self-service upload is provided.

## Publication governance limitation

The snapshots are explicitly seeded synthetic demonstration data. There is **no staff approval/publish UI** in this milestone. A future authorized publishing workflow must require deliberate staff approval, explain what is visible, and audit each publish/revoke event. Until then, updates to staff cases are intentionally not reflected in student content. Do not confuse demo publication records with real approval by UNidex or educational institutions.

## Database migration

New additive Alembic revision `c43f0a20d4e1` adds four tables without altering the seven original staff tables or their history. Migrations run explicitly before startup; unversioned unknown databases are refused. Verified using a formerly versioned M03 synthetic database: existing seven cases, 28 events and an edited program value survive migration/startup. New student users and public snapshots are seeded independently and idempotently.

## Exact test commands (run from repository root)

```bash
PYTHONPATH=backend python -m pytest backend/tests -q
node --check frontend/app.js
node --check frontend/student.js
node --check frontend/student-i18n.js
node scripts/locale_smoke.cjs
node scripts/render_locale_smoke.cjs
node scripts/student_locale_smoke.cjs
```

Local HTTP verification was executed against a new SQLite DB migrated to head, Uvicorn bound to `127.0.0.1:8013`:

```bash
python scripts/http_live_smoke.py --base http://127.0.0.1:8013
INTAKEFLOW_BASE_URL=http://127.0.0.1:8013 python scripts/student_http_smoke.py
```

Both completed successfully. Chromium attempts (`scripts/browser_smoke.py`, `scripts/student_browser_smoke.py`) failed at navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`, not at an application assertion.

## Manual browser acceptance (pending)

1. Start the upgraded synthetic server, open `/student` in a fresh private window. Check Arabic text, `lang=ar`, `dir=rtl`, keyboard Tab/focus indicators and 390px responsive scrolling.
2. Enter an incorrect demo student password. Confirm the Arabic message and preserved username. Then log in as `demo.student1`.
3. Verify published stage, academic transcript needing correction, a clear next action, and the dated approved milestone timeline. Check that the page never claims an admission or visa decision.
4. Switch to English; check LTR text, date/labels, no cropped buttons, and that a reload preserves language preference. Switch back to Arabic.
5. Sign out. Test direct `/api/student/overview` and `/api/student/cases/3` as an unauthenticated user; neither must reveal anything.
6. Log in as `demo.student2`: stage should be document collection; passport state should say **قيد التحقق** (not confirmed). A direct changed case ID should return 404.
7. Log in as `demo.student3`: neutral unpublished message, not fabricated progress.
8. In a different browser profile, log in to the staff workspace `/` as `demo.admin`. Confirm briefing, case update, analytics and export are unaffected; the student publication must remain unchanged until deliberately published.
9. Capture actual screenshots of `/student` Arabic/English desktop and mobile, and staff Arabic/English only after the tests succeed. Review Chrome console for errors, focus behavior, horizontal overflow and keyboard access.

## Unresolved

Real Chrome visual acceptance, font shaping/spacing, mobile Safari/Android, screen-reader review, production security/hardening, locale-specific UX interview, customer sign-off, PostgreSQL runtime reconciliation, and controlled publication UI. No student registration, visa filing, payments, uploads, notifications, messaging or external integrations.

**Recommended M05:** On the authorized Windows machine, perform the genuine student + staff Playwright/manual acceptance. Correct observed UX issues before building staff-controlled approval/re-publish governance. Seek UNidex discovery feedback before exposing customer data.
