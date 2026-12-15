## 2026-12-15 — production readiness pass (latest)
- Final acceptance report: `PRODUCTION_READINESS_REPORT.md` (public beta CONDITIONAL GO, production NO-GO).
- Tests 169/169 on SQLite and PostgreSQL 16; 337 programmes at 7 institutions (XMUM added).
- Blocker: staging `DATABASE_URL` in Render is a placeholder; see `OWNER_ACTIONS_REQUIRED.md`.

# Project status

_Last updated: 2026-12-15_

## Live
- Staging (synthetic data only): https://unidex-intakeflow.onrender.com, deployed from `main` on Render Free (Singapore), database Neon Free (Singapore). Staging banner on. Manual deploys.
- Repository: https://github.com/salma3dnan/unidex-intakeflow. Development branch for the upgrade: `upgrade/m11`.

## Done (M10, on `main`)
Public bilingual site, university/programme/English-centre discovery (15 institutions, 3 centres), enquiries with staff inbox, personal invitations, student portal, staff workspace, security hardening, CI, free staging deployment, restart-safe local launcher.

## M11 (branch `upgrade/m11`, not deployed; `main` and the staging site are unchanged)
- **Institutions — complete against the official lists:**
  - 520 records: 20 public universities (all 20 states verified), 36 polytechnics, 106 community colleges, and 358 private HEIs (JPT register, 31 Jul 2026).
  - 0 names left unverified.
  - The KDN international-approval lists are fully placed (278/278 rows); 203 institutions are approved.
  - Private websites: 28 confirmed; 118 candidates are still unconfirmed (task T12).
- **Programmes:** 152 records from official fee pages and documents (UM, UTM-MJIIT, Heriot-Watt Malaysia, Monash Malaysia). Only verified values are published. The MQA request is drafted.
- **Public tools:** `/programmes`, `/compare`, `/fees`, `/intakes`, `/scholarships`, `/eligibility` (pathways and recommendations), `/saved` (browser-only list).
- **Staff:** research dashboard with proposals and four-eyes approval, update history, Excel export/import, approved-change export and apply script, and an audit log.
- **Assistant:** answers verified institution facts and programme fees with sources. An optional Anthropic provider has citation and number guardrails; it needs a server-side key and is not enabled.
- **Security:** private document storage (encrypted, role-based access, audited) is implemented and tested but disabled by default. Audit events are persisted.
- **Tests:** 160 automated tests pass. Browser checks passed in Arabic and English, on desktop and mobile.
- **Resume points:** `data/research/progress.json` (task queue T1–T16) and `docs/DATA_COVERAGE_REPORT.md`.

## Not real-student ready
The owner approved the free setup for staging/demo with synthetic data only. Before real students: paid or otherwise backed-up hosting, private document storage, password reset/email verification, privacy review (PDPA 2010). See `IMPLEMENTATION_PLAN.md`.

## Owner actions pending
1. Ask GitHub Support to purge the cached commit `00eedd28…` (see `docs/HISTORY_CLEANUP_2026-12-15.md`).
2. Send the MQA data request (`docs/MQA_DATA_REQUEST.md`).
3. Approve the deployment of `upgrade/m11` to staging (this needs a database migration on Neon).
4. Before real student data: choose private object storage and a backup plan, and decide whether to use an AI provider (and its key).
