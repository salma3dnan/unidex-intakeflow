# UNidex — production readiness report (final acceptance)

Date: 2026-12-15 · Branch `upgrade/m11` (not merged) · `main` unchanged at `e31e219` · M10 site and database not touched.

## 1. What is complete

- **Platform (WS3/WS4)**
  - Bilingual public site (Arabic RTL default, English LTR) covering:
    - institutions;
    - programme search and filters;
    - comparison;
    - tuition comparison;
    - intake calendar;
    - scholarships;
    - "what fits me" eligibility;
    - saved items.
  - Student portal:
    - profile and personal recommendations with three-state eligibility and reasons;
    - application *requests to UNidex*, worded so they are never presented as university submissions;
    - messages and withdrawal;
    - email verification, password reset, consents and account deletion.
  - Staff workspace (from M10): enquiries, cases, assignments, notes, follow-up tasks, the publication desk and analytics.
  - New in M11:
    - application queue;
    - research proposals with four-eyes review;
    - Excel import and export;
    - audit log;
    - email outbox;
    - privacy-masked journey analytics.
- **Research (WS2)**
  - 520 institutions reconciled 100% against four official government lists.
  - 337 programmes at 7 institutions, built from official university documents. Every value has a source and a date.
  - Unverified facts appear to users as "confirmation required". No fee is ever inferred from a faculty-level figure.
- **Security and privacy (WS5)**
  - See `SECURITY_AUDIT.md`.
  - Personal email addresses were removed from reachable Git history.
  - Draft privacy policy and terms against PDPA 2010 (as amended in 2024).
  - Retention job; document uploads disabled.
- **Design and UX (WS6)**
  - Brand assets unchanged.
  - 48 automated accessibility and responsive checks pass (desktop, tablet and mobile).
  - Branded bilingual 404.
  - Fixed three untranslated drop-downs and a missing "Forgot password?" link.
- **Infrastructure (WS1/WS7)**
  - A separate Render service (`unidex-intakeflow-m11`) and Neon branch (`m11-staging`) are created on free plans.
  - The migration rehearsal passed on PostgreSQL 16: upgrade, rollback, re-upgrade, with data preserved.
  - Production guide with costs written. Nothing paid has been activated.
- **Documents (WS8)**
  - `PRODUCTION_READINESS_REPORT.md`, `LAUNCH_CHECKLIST.md`, `SECURITY_AUDIT.md`, `DATA_COVERAGE_REPORT.md`, `TEST_REPORT.md`, `PRODUCTION_DEPLOYMENT_GUIDE.md`, `OWNER_ACTIONS_REQUIRED.md` and `USER_ACCEPTANCE_TEST_PLAN.md`.
  - Updated README.
  - Screenshots in `screenshots/m11/`; evidence in `docs/evidence/`.

## 2. What remains

- **The staging deploy is not live.** Render has a 6-character placeholder saved as `DATABASE_URL`, so the service returns 503. After the owner pastes the real Neon string:
  - deployed smoke tests;
  - deployed screenshots;
  - first-admin creation.
- **Programme research.** 16 public universities and most private institutions have no programme data yet. Scholarships and deadlines are almost empty.
- **Accreditation.** Status is not checked against the MQA register (MQR), pending the MQA request.
- **No study-cost (living cost) estimator.** No official, dated living-cost source has been verified, so none is shown rather than inventing figures.
- **Not yet tested:**
  - real email delivery (no SMTP provider);
  - a manual screen-reader pass;
  - an external penetration test;
  - load testing.

## 3. Actual coverage

- **Institutions:** 520 of 520 on the official lists:
  - public universities 20/20;
  - polytechnics 36/36;
  - community colleges 106/106;
  - private institutions 358/358.
- **Programmes:** 337 programmes at UM, UTM, USM, UMPSA, XMUM, Heriot-Watt and Monash.
  - Public universities with programme data: 4 of 20.
- **Verified field coverage across the 337 programmes:**

  | Field | Coverage |
  |---|---|
  | International fees | 96% |
  | Duration | 47% |
  | Application fee | 23% |
  | Local fees | 21% |
  | Intakes | 13% |
  | Entry requirements | 13% |
  | English requirements | 13% |
  | Deadlines | 1% |
  | Scholarships | 0% |
  | MQA status | 0% |

## 4. Data limitations

See `DATA_COVERAGE_REPORT.md`. In brief:

- Fees can change. The source dates are 2025–2026.
- USM fees are in USD and are not converted.
- The 6% SST on international fees is not added.
- Fees are withheld for 12 programmes: UM 5 (two official documents conflict), UTM 5 (the fee band for the field is ambiguous) and UMPSA 2 (programme names do not align with certainty). IIUM is skipped because it publishes fees per faculty only.
- Eligibility results are indicative and are not admission decisions.

## 5. Tests and evidence

| Check | Result |
|---|---|
| Automated suite, SQLite | **169 / 169** |
| Automated suite, PostgreSQL 16 | **169 / 169** |
| Migration rehearsal | Passed |
| Accessibility and responsive checks | 48 / 48 |
| English-mode localisation scan | 19 pages clean |
| End-to-end student ↔ staff journey | Pass (AR desktop, EN mobile) |
| pip-audit | No known vulnerabilities |
| Secret scan | 0 problems |

Details are in `TEST_REPORT.md`. Deployed-site testing is still outstanding (§2).

## 6. Security findings

- **Fixed and tested:**
  - Git-history personal data (except the GitHub cache);
  - account enumeration on password reset;
  - staging indexing;
  - opaque `DATABASE_URL` failures, which now log only the URL's shape, never its value;
  - outbox address exposure.
- **Open, owner action:**
  - GitHub Support purge of cached commit `00eedd28…`;
  - SMTP setup;
  - external penetration test;
  - legal review and DPO.
- **Residual risks:**
  - free tiers have no SLA;
  - rate limiting is per IP only;
  - CSP allows inline styles.

## 7. Staging URL

**https://unidex-intakeflow-m11.onrender.com**

The service exists but is **not live**: it returns 503 until `DATABASE_URL` is corrected. I will not call it live until `/api/ready` returns 200 and the deployed checks pass.

## 8. Production hosting requirements and costs

Prices are from the providers' public pages on 2026-12-15. Nothing has been purchased.

| Item | Cost |
|---|---|
| Render Starter web service | USD 7/month |
| Neon Launch database (usage-based: about $0.106/CU-hour, $0.35/GB-month, 7-day restore) | ≈ USD 5–20/month |
| Domain | ≈ USD 1–5/month |
| Email provider (free tier at low volume) | — |
| Cloudflare Free | — |
| **Total** | **≈ USD 15–35/month** |

One-off costs not included: legal review and the penetration test. Details are in `PRODUCTION_DEPLOYMENT_GUIDE.md`.

## 9. Owner-only actions

See `OWNER_ACTIONS_REQUIRED.md`. The most urgent:

1. Paste the Neon `m11-staging` connection string into Render's `DATABASE_URL`, then use Save, rebuild and deploy.
2. Create the admin at `/setup`, then delete `ADMIN_SETUP_TOKEN`.
3. Confirm which accounts own the M10 site.
4. Send the GitHub Support request.
5. Send the MQA request.
6. Arrange a legal review and name a DPO.
7. Choose the paid hosting, domain and email provider.
8. Approve the merge and the launch.

## 10. GO / NO-GO

| Stage | Decision | Reason |
|---|---|---|
| **Public beta** (staging, invited testers, synthetic data) | **CONDITIONAL GO** | Code, tests and security controls are ready. Conditions: the staging deploy goes live after the `DATABASE_URL` fix, the deployed smoke tests pass, and the owner runs the UAT plan. |
| **Production** (real students, public launch) | **NO-GO** | Needed first: paid always-on hosting with backups; a working email provider; legal review of the privacy policy and terms, plus a named DPO; the GitHub cache purge; an external security review; and broader programme coverage, or the owner's explicit acceptance of the current coverage. |

Nothing has been merged to `main` and nothing has been launched. Both wait for the owner's approval of this report.
