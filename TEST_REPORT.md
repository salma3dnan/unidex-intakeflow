# Test report — UNidex M11

Date: 2026-12-15 · Branch `upgrade/m11` · All results below come from runs made on this date. Nothing here is estimated.

## 1. Automated test suite

| Run | Engine | Result |
|---|---|---|
| `pytest -q backend/tests` | SQLite (temporary file per test) | **169 passed, 0 failed** |
| `TEST_PG_URL=… pytest -q backend/tests` | PostgreSQL 16 (local, disposable database) | **169 passed, 0 failed** |

Running on PostgreSQL first exposed two SQLite-only assertions in the tests themselves (`json_extract`, `PRAGMA foreign_keys`). Both are now dialect-aware. No application code depended on them.

**Coverage areas.** The suite covers:
- authentication, sessions, CSRF and rate limits;
- staff RBAC;
- the case workflow and the publication desk with four-eyes approval;
- the student portal and cross-student isolation;
- student profile, recommendations, three-state eligibility, applications, messages and withdrawal;
- staff application scoping and analytics masking;
- registration, email verification, password reset (including no enumeration), consents and account deletion;
- the admin first-run setup;
- documents (disabled by default, with encryption);
- the research workflow (proposal → independent review → audit) and Excel import/export;
- the directory and programme API (search, compare, fees in MYR only, intakes, scholarships);
- the assistant (grounding and Arabic aliases);
- the security headers, the staging noindex, the sitemap and the branded 404;
- the M10 pre-flight and migrations.

## 2. Migration rehearsal (PostgreSQL 16)

`deploy/m11/migration_rehearsal.py`, re-run today with all nine M11 tables:

- M10 state `a7c3e1d2b410` with 82 synthetic rows.
- Upgrade to `d5e2b7c1a903`: row counts unchanged; 9 new tables.
- Downgrade to `a7c3e1d2b410`: row counts unchanged; 0 M11 tables left.
- Re-upgrade: row counts unchanged. **REHEARSAL PASSED.**

## 3. Accessibility and responsive checks (local, automated)

The script is `/tmp/a11y.py`; the raw output is `docs/evidence/a11y_responsive_2026-12-15.json`. It covered 16 public and portal pages plus one unknown URL, each at desktop (1366), tablet (820) and mobile (390) widths. That is 48 checks.

Each check covered:
- page `lang` and `dir`;
- a single `h1`;
- a `<main>` landmark;
- image `alt` text;
- labelled form controls;
- accessible names on links and buttons;
- horizontal overflow;
- JavaScript errors;
- load time.

**Result: 0 issues.** The slowest page load was 0.8 s on the local server.

Fixed during this check:
- Unknown page URLs returned raw JSON. They now return the bilingual branded 404, and API paths keep JSON. A test covers this.

A separate English-mode scan of 19 pages looked for Arabic text where English should appear. It found three `<select>` controls (student type, qualification, sort order) whose options stayed in Arabic. They are now fixed, and the rescan shows 0 pages with Arabic text.

**Limits.** These are automated heuristics, not a full WCAG 2.2 audit. They have not been tested with a screen reader such as NVDA or VoiceOver. That remains an item in the UAT plan.

## 4. End-to-end browser journeys (local)

| Journey | Viewport / language | Result | Evidence |
|---|---|---|---|
| Student: profile → recommendations (3 groups) → save → apply request → staff requests info + message → student sees message | desktop AR, mobile EN | pass, no JS errors | `screenshots/m11/student-journey-*.png`, `student-after-staff-message.png`, `staff-applications.png` |
| Public pages: programmes, fees, intakes, eligibility, 404 | AR desktop, EN tablet, AR/EN mobile | pass | `screenshots/m11/*-desktop.png`, `*-tablet.png`, `*-mobile.png` |

## 5. Failure scenarios tested

| Scenario | Expected | Result |
|---|---|---|
| Invalid or placeholder `DATABASE_URL` | Startup stops with a shape-only diagnostic and no secret in the logs | pass (unit test; also seen in the real Render log) |
| Duplicate application for the same programme | 409 | pass |
| More than 10 active applications | Rejected | pass |
| Student requests another student's application | 404 | pass |
| Expired or reused reset token | Rejected | pass |
| Admin setup after an admin exists, or with a wrong token | Refused, and the attempt is audited | pass |
| Document upload while disabled | 503 | pass |
| Analytics groups with fewer than 3 students | Masked | pass |

## 6. Dependency and secret scans

- `pip-audit -r backend/requirements.txt`: **no known vulnerabilities**.
- `scripts/check_no_secrets.py`: 309 tracked files checked, **0 problems**.

## 7. Not yet tested

- **The deployed staging site.** It has not started yet because its `DATABASE_URL` is invalid (an owner action). The deployed smoke tests and screenshots will be added once it is live.
- **Real email delivery.** No SMTP provider is configured; messages are verified only in the outbox table.
- **Load or performance testing beyond single-user page timings.**
- **A manual screen-reader pass and an external penetration test.**
