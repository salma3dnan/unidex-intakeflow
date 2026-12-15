# UNidex education research dataset

This folder is the **source of truth for researched Malaysian institution and programme data**. It is plain JSON so
that research can continue across sessions and every change is reviewable in Git. Nothing here is published to
students until it is imported through the staff approval queue (phase R6, not built yet).

## Layout

| Path | Content |
|---|---|
| `reference_lists/*.json` | Official lists (MOHE, JPPKK, JPT, MQA, EMGS). Each entry gets a stable `id`. Coverage is measured against these. |
| `institutions/*.json` | One file per category. One record per institution (main campus); branch campuses get their own record with `campus`. |
| `programmes/<institution-id>.json` | Programmes of one institution (phase R3). |
| `progress.json` | Checkpoint: what is done, what is next, and blockers. **Update it in every research commit.** |
| `../../research_inputs/` | Official documents the owner supplies (e.g. PDFs that cannot be fetched automatically). |

## Verification rules

1. **Only official sources count as verification**: government lists (MOHE/KPT, JPT, JPPKK, MQA/MQR, EMGS, KDN), the
   institution's own website, programme pages, prospectuses and fee schedules. Aggregators may be used to *find*
   leads, never to verify a value.
2. A value is either in `verified_fields` (a source in `sources` lists the field in `supports`) or in
   `unverified_fields`. Unknown values stay `null`. Never guess fees, intakes, accreditation or requirements.
3. Every source has `url` (https), `retrieved` (date) and `supports`.
4. Respect robots.txt and site terms. If a source cannot be fetched, record a blocker in `progress.json`; do not use
   mirrors or caches to get around it.
5. Fees: record `amount`, `currency`, `basis` (per year / per semester / total programme) and `student_type`
   (local / international). Never convert an annual fee into a total or the other way round.
6. Programme accreditation is separate from institution registration. Store the MQA reference (`mqa_ref`) when it
   is shown in the MQR; otherwise leave it `null`.

## Workflow for each research batch

```bash
python scripts/research/validate.py     # must print 0 error(s)
python scripts/research/coverage.py     # regenerates docs/DATA_COVERAGE_REPORT.md
git add data/research docs/DATA_COVERAGE_REPORT.md && git commit -m "research: <batch>" && git push
```

Commit after every batch (for example every 10-20 institutions) so no research is lost.

## Programme records (`programmes/<institution-id>.json`)

```json
{"institution_id": "my-ua-um", "programmes": [{
  "id": "my-ua-um--bachelor-of-computer-science", "institution_id": "my-ua-um",
  "title": "...", "level": "bachelor", "field_of_study": "...", "campus": "...", "faculty": "...",
  "duration": {"value": 4, "unit": "years"}, "study_mode": "full_time", "language_of_instruction": "English",
  "accreditation_status": "full", "mqa_ref": "MQA/FA1234",
  "fees": [{"amount": 0, "currency": "MYR", "basis": "per_year|per_semester|per_credit|total_programme",
            "student_type": "local|international", "academic_year": "2026/2027"}],
  "application_fee": null, "intakes": [], "application_deadlines": [], "entry_requirements": null,
  "english_requirements": null, "international_eligible": null, "scholarships": [], "application_url": null,
  "verified_fields": [], "unverified_fields": [], "sources": [{"id": "", "url": "https://", "retrieved": "YYYY-MM-DD", "supports": []}]}]}
```
Levels: foundation, certificate, diploma, advanced_diploma, bachelor, postgraduate_certificate, postgraduate_diploma,
master, doctorate, professional, language, short_course, tvet. `validate.py` rejects fees without a basis or student type.
