# Project status

_Last updated: 2026-12-15_

## Live
- Staging (synthetic data only): https://unidex-intakeflow.onrender.com, deployed from `main` on Render Free (Singapore), database Neon Free (Singapore). Staging banner on. Manual deploys.
- Repository: https://github.com/salma3dnan/unidex-intakeflow. Development branch for the upgrade: `upgrade/m11`.

## Done (M10, on `main`)
Public bilingual site, university/programme/English-centre discovery (15 institutions, 3 centres), enquiries with staff inbox, personal invitations, student portal, staff workspace, security hardening, CI, free staging deployment, restart-safe local launcher.

## In progress (M11, branch `upgrade/m11`, not deployed; `main` and the staging site are unchanged)
- **Phase 1 institutions — done:** 520 records from official lists: 20 public universities, 36 polytechnics, 106 community colleges, 358 private HEIs from the JPT register (31 Jul 2026) with KDN international-student approval matched for 183 rows. Public universities: 20/20 states verified. Open: 26 names to review (T2), 95 unmatched KDN rows (T3).
- **Public directory** `/directory` (verified values only, sources and verification dates) and contact details/WhatsApp across the site and student portal.
- **Phase 2 programmes — blocked:** schema and validator ready; MQA MQR robots.txt disallows `/MQR/` (owner decision T4).
- **Phase 4 staff research dashboard — done (read-only):** staff route 06, coverage, unverified/missing filters, sources, duplicates, task queue, CSV export.
- **Phase 5 assistant — done (no model):** grounded retrieval with sources on `/directory`, PII refusal, rate limit, `ASSISTANT_PROVIDER=none` only.
- **Phase 6 security — documented + guards:** `docs/M11_SECURITY_AND_DATA_PROTECTION.md`.
- Tests: 143 passing. See `docs/DATA_COVERAGE_REPORT.md` and `data/research/progress.json`.

## Not real-student ready
The owner approved the free setup for staging/demo with synthetic data only. Before real students: paid or otherwise backed-up hosting, private document storage, password reset/email verification, privacy review (PDPA 2010). See `IMPLEMENTATION_PLAN.md`.

## Owner actions pending
1. Approve (or not) a force-push that rewrites `upgrade/m11` history to remove personal staff emails still present in commit `00eedd2`.
2. MQR programme data: ask MQA for permission/export, or approve using per-institution official pages instead.
3. Before real student data: private document storage, backups beyond Neon Free, AI provider choice (if any).
