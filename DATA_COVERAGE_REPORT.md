# Data coverage report (summary)

The full generated report, with the per-field and per-institution tables, is `docs/DATA_COVERAGE_REPORT.md`. It is produced by `scripts/research/coverage.py`. This summary was written on 2026-12-15.

## Institutions — 520 records, every one listed on an official government register

| Category | Records | Reference list coverage |
|---|---|---|
| Public universities | 20 | 20 / 20 (MOHE list) |
| Polytechnics | 36 | 36 / 36 (MOHE list) |
| Community colleges | 106 | 106 / 106 (JPPKK directory) |
| Private institutions (universities, university colleges, colleges, foreign branch campuses) | 358 | 358 / 358 (JPT register of private HEIs) |

- Verified official website: 251 of 520.
- Verified state: 519 of 520.

## Programmes — 337 records at 7 institutions, from official university documents only

| Institution | Programmes | Main verified fields |
|---|---|---|
| Universiti Malaya | 77 | International fees (71), application links |
| Universiti Teknologi Malaysia | 45 | Fees by field band, duration, intakes, entry and English requirements |
| Universiti Sains Malaysia | 60 | International fees (USD per semester, as published) |
| Universiti Malaysia Pahang Al-Sultan Abdullah | 41 | Total programme cost, duration |
| Xiamen University Malaysia | 44 | 2026 international fees, duration, application fee |
| Heriot-Watt University Malaysia | 38 | International and local fees |
| Monash University Malaysia | 32 | International and local fees, duration, application fee |

Public universities with programme data: **4 of 20**. Private universities with programme data: **3**.

| Field (all 337 programmes) | Verified |
|---|---|
| International fees | 96% |
| Local fees | 21% |
| Duration | 47% |
| Application fee | 23% |
| Intakes | 13% |
| Entry requirements | 13% |
| English requirements | 13% |
| Application deadlines | 1% |
| Scholarships | 0% |
| Accreditation status (MQA register) | 0% |

## Data limitations (read before relying on the data)

**Fees**
- **No inferred fees.** A fee is shown only when the official document gives it for that programme.
- **Universiti Malaya:** 5 fees are withheld because two UM documents conflict. One programme has no fee at all.
- **IIUM:** skipped, because it publishes fees per faculty rather than per programme.
- **UTM:** 5 fees are withheld because the fee band for the programme's field is ambiguous.
- **UMPSA:** 2 fees are withheld because the programme names did not align with certainty.
- **Currencies:** USM fees are in USD and are not converted. Comparisons and budgets use MYR fees only.
- **Dates:** fees are dated by the source, for example XMUM "as of November 2025" and UM "updated 22 Oct 2025". They can change. The SST of 6% on fees for non-Malaysian students is not added to displayed fees.

**Accreditation**
- XMUM pages print MQA references, and these are stored as published.
- **Accreditation status is not yet checked against the MQA register (MQR).** The MQA data request has been drafted (`docs/MQA_DATA_REQUEST_EMAIL.md`) and is an owner action.

**Gaps**
- Scholarships and deadlines are mostly empty. No scholarship is shown until it is verified.
- Missing facts are shown to users as **"Confirmation required from the institution"**.
- 16 public universities and most private institutions still have no programme data.
