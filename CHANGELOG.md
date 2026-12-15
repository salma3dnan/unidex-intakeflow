# Changelog

## Unreleased (`upgrade/m11`)
- Research dataset structure (`data/research/`), validator, coverage report, progress checkpoint.
- Official lists: 20 public universities (MOHE), 36 polytechnics (MOHE/JPPKK); 56 institution records.
- Project resume documents: CLAUDE.md, PROJECT_STATUS.md, IMPLEMENTATION_PLAN.md.
- 106 community colleges; 358 private HEIs from the JPT register with KDN international approval; public `/directory`.
- Official contact details (email, phone, WhatsApp) on all public pages and the student portal.
- Programme schema and validator (no programme data yet).
- Staff research dashboard (read-only) with CSV export.
- Public grounded assistant (no AI model; verified data with sources).
- Security doc for private documents, audit and backups; guard tests.
- History privacy cleanup of `upgrade/m11` (force-with-lease); 27 register names resolved; KDN lists re-parsed (278/278).
- 152 programme records (UM, UTM-MJIIT, Heriot-Watt Malaysia, Monash Malaysia) and 4 scholarships from official sources.
- Programme search, comparison, tuition comparison, intake calendar, scholarships, eligibility pathways, recommendations, saved list.
- Staff proposals with four-eyes approval, Excel import/export, update history, audit events (migration b81e4c2d9a10).
- Assistant: programme fees from verified data; optional Anthropic provider with guardrails (not enabled).
- Private document storage implemented and tested, disabled by default.

## M10 (main)
- See `docs/M10_IMPLEMENTATION_REPORT.md`; free staging deployment on Render + Neon; restart-safe local launcher.
