# Legacy browser scripts (M05–M08)

These Playwright scripts target routes that **M09 already replaced** (staff sign-in at `/`, a student sign-in form at `/student`).
In M10 QA they were run against an untouched copy of M09 and failed at the same first step, so they were already stale before M10.
They are kept for traceability only. Use `scripts/m10_browser_acceptance.py`, which covers the M09 journeys
(registration, unified sign-in, publication desk draft → preview → publish → student view) plus the M10 website.
