# Project status

_Last updated: 2026-12-15_

## Live
- Staging (synthetic data only): https://unidex-intakeflow.onrender.com, deployed from `main` on Render Free (Singapore), database Neon Free (Singapore). Staging banner on. Manual deploys.
- Repository: https://github.com/salma3dnan/unidex-intakeflow. Development branch for the upgrade: `upgrade/m11`.

## Done (M10, on `main`)
Public bilingual site, university/programme/English-centre discovery (15 institutions, 3 centres), enquiries with staff inbox, personal invitations, student portal, staff workspace, security hardening, CI, free staging deployment, restart-safe local launcher.

## In progress (M11, branch `upgrade/m11`)
- Research dataset (`data/research/`): official lists of 20 public universities and 36 polytechnics recorded; websites/states being verified. See `docs/DATA_COVERAGE_REPORT.md`.

## Not real-student ready
The owner approved the free setup for staging/demo with synthetic data only. Before real students: paid or otherwise backed-up hosting, private document storage, password reset/email verification, privacy review (PDPA 2010). See `IMPLEMENTATION_PLAN.md`.

## Owner actions pending
1. Download the latest JPT registers (private HEIs; KDN approval list) from the JPT IPTS page and add them to `research_inputs/` (Google Drive blocks automated reading).
2. Decide on an AI provider key (Gemini free tier uses prompts to improve Google products; see plan).
