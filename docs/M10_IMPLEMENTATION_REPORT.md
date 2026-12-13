# M10 implementation report — UNidex × IntakeFlow

Date: 13 December 2026 · Base: M09 (`06-UNidex-IntakeFlow-M09`, left untouched) · Work folder: `07-UNidex-M10`
All counts below come from commands actually run on 13 December 2026. Nothing was deployed.

## 1. Baseline (before any change)

- The M09 folder matched `PROJECT_MANIFEST_M09.txt`, apart from Windows line endings, an edited README and `M09_QA_EVIDENCE.md`, four scripts older than the manifest, and five manifest-listed M07/M08 files missing from the folder.
- M09 was not under Git. M10 history starts with an exact (line-ending-normalised) M09 baseline commit.
- Baseline tests: **70 passed, 2 failed out of 72**. The 2 failures were a date "time bomb" in `test_bi_export.py` (fixed snapshot date 23 Nov 2026, earlier than the edits each test makes). Fixed in M10; the suite then reached 72/72 before any feature work.
- Node checks passed; `student_locale_smoke` reported 8/8 (M09 docs said 9/9 because the folder held an older copy of the script).

## 2. What was implemented

### Public website (new)
| Page | Purpose |
|---|---|
| `/` | Home: clear value proposition, two calls to action, search, six services, three discovery entry points, five-step journey, "what UNidex does and does not decide", skyline photo, enquiry band. Mascot on this page only. |
| `/universities` | Search + filters (type, state, level, study area), result count, URL-synced filters, compare up to 3 institutions, bilingual comparison table. |
| `/universities/{slug}` | Institution profile: facts, levels, study areas, official link, last-checked date, "what we confirm with you", enquiry CTA pre-filled. |
| `/programs` | Study options (institution × area × level) with indicative durations; "show more" pagination. |
| `/english` | English-language centres with locations and course types; EMGS age rule with source. |
| `/services` | Six services, each with what it includes / who it is for / how it works / next step. No prices. |
| `/guide` | Nine stages from choosing to arrival; each states UNidex's role and **who makes the official decision**. |
| `/faq`, `/privacy`, `/contact`, 404 page | FAQ (9), privacy notice reflecting actual behaviour, accessible enquiry form. |
| `robots.txt`, `sitemap.xml`, meta/OpenGraph tags | SEO; staff, student and API paths disallowed. |

Data policy: 15 institutions and 3 English centres with facts from official websites/public directories, each dated.
No fees, intakes, rankings, testimonials, statistics or partnerships are published (see `docs/M10_COMPETITOR_ANALYSIS_AND_IA.md`).
Photography: 4 Pexels photos (licence checked, sources/photographers in `frontend/photos/ASSET_MANIFEST.json`), WebP, lazy-loaded, no identifiable endorsers.
Fonts: Alexandria and Tajawal self-hosted (OFL), removing the Google Fonts dependency.

### Student journey
- Enquiry → staff triage → **case opened from the enquiry** → personal invitation → registration → identity-checked linking → published updates.
- Registration now requires a **personal, single-use, email-bound, expiring invitation code** (shared code only in explicitly configured demo mode).
- Portal adds one plain status (*Under review / Awaiting information from you / In progress*), a disclaimer that it is not an admission or visa decision, guidance links and a help/contact panel. M09's published-snapshot rendering is unchanged.

### Staff workspace
- Briefing shows **new enquiries** as a clickable metric.
- **Enquiry inbox**: status tabs with counts, new/unassigned highlighting, detail view, status, assignment, notes, activity log, **open a follow-up case**, issue invitation, admin erasure with deletion log.
- **Accounts & invitations** (admin): issue/revoke invitations (code shown once), pending accounts, identity-checked linking UI for the M09 API.

### Security and operations
Fail-closed production settings, no default credentials, database-backed rate limits, CSP and security headers, trusted hosts, generic error handler with request ids, audit logging, retention job, `bootstrap_admin.py` for non-demo databases, non-root Docker image with health check, `.env.example` with placeholders only, secret scanner, GitHub Actions CI. Details: `docs/SECURITY.md`, `docs/DEPLOYMENT.md`.

### New and changed files (summary)
- Backend: `settings.py`, `security.py`, `catalog.py`, `data/catalog.json`, `public_api.py` (new); `main.py`, `models.py`, `seed.py`, `student_seed.py` (changed); migration `a7c3e1d2b410` (additive).
- Frontend: `site/site.css`, `site/site.js`, `site/strings.js`, `site/fonts.css`, 11 generated pages, `staff-inbox.js`, `fonts/`, `photos/` (new); `unidex.js`, `app.js`, `index.html`, `student.js`, CSS files (changed).
- Scripts: `build_pages.py`, `m10_browser_acceptance.py`, `retention.py`, `bootstrap_admin.py`, `check_no_secrets.py` (new); smoke scripts read credentials from the environment; M05–M08 browser scripts moved to `scripts/legacy/`.
- Docs: this report, `SECURITY.md`, `DEPLOYMENT.md`, competitor analysis; M01–M09 docs moved to `docs/history/` with credentials and local paths redacted.

## 3. Test results (actual counts)

| Suite | Result |
|---|---|
| Backend pytest (`backend/tests`, SQLite) | **108 passed, 0 failed** (72 from M02–M09 + 36 new) |
| Line coverage (`backend/intakeflow`) | **95 %** (1,824 statements, 96 missed) |
| Frontend syntax (`node --check`, 12 files) | 12/12 |
| Localisation and behaviour harnesses | locale 12/12 · render 6/6 · student locale 8/8 · publication 6/6 · preview guard PASS · student truthfulness 5/5 |
| Live HTTP smokes (M09 scripts) on SQLite | 3/3 PASS (`http_live_smoke`, `student_http_smoke`, `publication_http_smoke`) |
| Browser acceptance (`m10_browser_acceptance.py`, Chrome 1366/768/390/360, AR+EN) on SQLite | **10/10 PASS** — 96 page renders without overflow or broken images; keyboard; discovery/comparison; enquiry; triage + case + invitation; invitation registration + role separation; M09 publication flow; axe; no JS errors; no missing assets |
| Same browser acceptance on **PostgreSQL 16** | **10/10 PASS** |
| PostgreSQL migrations | 6/6 revisions to `a7c3e1d2b410`; M09 analytics SQL: 7 × `CREATE VIEW` |
| M09 → M10 data upgrade (copy of an M09 demo DB) | All rows preserved (7 cases, 28 events, 2 staff, 3 student accounts, 2 publications, 2 audit records, 13 documents, 7 tasks); original file hash unchanged; M10 runs on the upgraded copy |
| Accessibility (axe-core 4.14, WCAG 2.1 A/AA, 12 pages × 2 languages) | 24 audits, **0 violations** (after fixing gold-text contrast found on the first run) |

Not run / not possible here: manual screen-reader testing (NVDA/VoiceOver), testing on physical phones, Safari/Firefox (only Chromium was automated), Lighthouse performance scores, load testing, and tests on your Windows machine (its Linux shell was still installing when the baseline ran). The M05–M08 browser scripts fail at their first step on both M09 and M10 (stale routes) and were archived.

## 4. Security audit summary

bandit: 0 high, 0 medium, 1 low (M09 offline exporter `assert`). pip-audit: no known vulnerabilities. Secret scan: 0 findings across all tracked files.
Eight M09 weaknesses were fixed (default demo seeding with published passwords, shared default invitation code, credentials on the sign-in page, missing sign-in throttling, missing headers, third-party fonts, silent ephemeral secret, verbose health endpoint). Full table and residual risks: `docs/SECURITY.md`.

## 5. M09 functionality preserved

| M09 capability | Evidence in M10 |
|---|---|
| Arabic-first RTL with English switch, shared locale preference | locale harnesses; browser acceptance AR/EN |
| Unified sign-in with role routing, separate staff/student cookies | `test_unidex_registration_m09` (unchanged logic); acceptance |
| Registration creating an unlinked pending account (now by invitation) | M09 registration tests pass; production-journey test |
| Admin-only identity-checked linking with audit table | M09 tests; production-journey test; new UI |
| Staff briefing, casebook, document/stage/task updates with events | M02/M03 tests; `http_live_smoke` |
| Publication Desk: private draft, exact preview, review gate, publish/correct/withdraw, audit | M05 tests, `preview_guard_m06`, `publication_http_smoke`, browser acceptance |
| Students see only published snapshots; no internal data leakage | M04/M05 tests, `student_http_smoke`, `student_truthfulness_m06` |
| Analytics, CSV export, Power BI export, PostgreSQL views | M02/M03/BI tests; 7 views created on PostgreSQL |
| Original logo and mascot, unaltered; mascot only on the welcome/home page | files byte-identical to M09 (SHA-256 unchanged); used only on `/` |

Behaviour changes: demo data and demo registration are now opt-in; demo passwords must be set (or are generated); the shared code has no default; demo credentials no longer appear on the sign-in page.

## 6. Remaining issues and decisions for UNidex

1. **GitHub**: the repository `salma3dnan/unidex-intakeflow` must be created by you (I can't create repositories); I push once it exists.
2. **Deployment**: no hosting account, domain or managed PostgreSQL was provided, so nothing was deployed (`docs/DEPLOYMENT.md` lists what is needed). Production needs your explicit approval.
3. **Email**: no provider; invitation codes are emailed manually by staff. Email ownership is not verified automatically.
4. **Password reset / staff MFA**: not implemented.
5. **Content**: catalogue is a curated starting set; fees, intakes, entry requirements, prices, contact phone/WhatsApp and any testimonials need verified input from UNidex.
6. **Legal**: privacy notice and retention period (12 months default) need UNidex/legal approval. No open-source licence was chosen for the code; brand assets remain UNidex property.
7. **Human testing**: usability sessions with students and staff, screen-reader and real-device testing.
8. **BI export** keeps M09's rule that only the synthetic `IF-` demo dataset can be exported; real exports need a data-protection decision.
