# Implementation plan (M11 upgrade)

Order follows the owner's brief (2026-12-15). Status: [x] done, [~] in progress, [ ] not started, [!] blocked.

1. [x] Audit and baseline (M10 audited; 119 tests; backup bundle; branch `upgrade/m11`).
2. [~] Research pipeline: official reference lists, validator, coverage report, resumable checkpoint (`data/research/progress.json`).
3. [~] Institutions: public universities (20), polytechnics (36) and community colleges (104 of 106) recorded with official sources; 8 university states still to confirm.
4. [!] Private universities, university colleges, branch campuses, private colleges: blocked on the JPT register PDF (owner download).
5. [ ] Programmes per institution from official programme pages and the MQR (MQA register), with fees/intakes only where officially published.
6. [ ] Database: relational tables for institutions, campuses, programmes, fees, intakes, requirements, accreditation, sources, verification history, pending updates; idempotent import from `data/research`.
7. [ ] Staff review queue for proposed data changes (approve/reject/edit; nothing auto-published).
8. [ ] Discovery: search over the imported data (level, field, state, budget, intake, scholarship), comparisons, saved items.
9. [ ] Official contact details (email, phone, WhatsApp with prefilled AR/EN messages) on footer, contact page, portal, floating button.
10. [ ] AI assistant: provider abstraction, database-grounded answers with sources, rate limits, non-AI fallback, WhatsApp handoff. Needs an API key from the owner; Gemini free tier may use prompts for product improvement, so no personal data is sent.
11. [ ] Student applications and documents: requires private object storage; not on the free staging setup with real data.
12. [ ] Security for real data: password reset, email verification, document storage, PDPA review.
13. [ ] Responsive audit at 320-1920 px with screenshots.
14. [ ] Production deployment decision for real students (owner).
