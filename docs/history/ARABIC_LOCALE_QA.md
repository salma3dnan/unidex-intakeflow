# Arabic-first localization — executed QA evidence

Scope: isolated continuation of **M03 ZIP**. Existing data and original Windows portfolio directories were not touched; no actual UNidex records were used. All tests run against deterministic synthetic data.

## Executed commands and outcomes

```text
$ python -m pytest backend/tests -q
........................................ [100%]
40 passed in 9.90s
```

```text
$ node --check frontend/i18n.js
[exit 0]
$ node --check frontend/app.js
[exit 0]
$ node scripts/locale_smoke.cjs
12/12 localization contracts passed
$ node scripts/render_locale_smoke.cjs
6/6 rendered view contracts passed
```

Fresh isolated SQLite migrations were applied:

```text
Running upgrade -> 594880aa8db5, initial relational schema
Running upgrade 594880aa8db5 -> 8bd5912c0220, Validate document correction reasons
Health 200 {'status': 'ok', 'demo_mode': True, 'database': 'sqlite'}
```

Live server: `127.0.0.1:8018`, temporary synthetic SQLite database, ephemeral local-only session key. This server was not a Windows deployment.

```text
$ python scripts/http_live_smoke.py --base http://127.0.0.1:8018
PASS HTTP: health → login → briefing → case → status change → new event → analytics → CSV → logout
PASS HTTP: private export contains no student alias; no-store headers present

GET /                  200 text/html
GET /assets/app.js     200 text/javascript
GET /assets/i18n.js    200 text/javascript
GET /assets/styles.css 200 text/css
GET /api/health       200 application/json
PASS serving Arabic shell and local JS assets from live FastAPI
```

**Real browser attempt:** launched locally using Playwright and `/usr/bin/chromium` against the running server. `page.goto('http://127.0.0.1:8018/')` returned `net::ERR_BLOCKED_BY_ADMINISTRATOR`. **No genuine browser screenshot could be captured; no visual, keyboard, focus, mobile overflow or console acceptance is claimed.** The new `scripts/browser_smoke.py` is ready to run on a real Windows Chrome/Playwright environment and will save only actual browser captures into `screenshots/`.

**PostgreSQL:** no new database runtime verification was attempted in this localization addendum. Previous M03 PostgreSQL pending status remains unchanged.

## Regression risks and boundaries

- Additive rule-evidence fields preserve existing API keys and analytic metrics. API/CSV storage remains language-neutral for audit and Power BI.
- Unknown legacy events and user-entered reasons may remain in their original language; the system does not claim translation of arbitrary historical content.
- Preference persists per-browser, not per authenticated staff account.
- Arabic font fallback on target machines, assistive technology announcements, actual RTL alignment, mobile horizontal overflow, and bidirectional names require genuine visual/manual acceptance.
- No requirements have been validated with UNidex. No student portal exists. No real client metrics are claimed.

## Windows acceptance checklist

Use a fresh separate synthetic M03 Arabic folder and database. The new archive should **not** overwrite an older running M03 installation or its SQLite DB.

1. Open new local server (`scripts/start-local.ps1`) and browse to `http://127.0.0.1:8008`.
2. In a clean browser profile: verify `html lang=ar dir=rtl`, sign-in heading, right-to-left layout and the **English** switch on first load.
3. Invalid password: the error must appear in Arabic without erasing username. Valid admin sign-in: `demo.admin`/`<demo password from your local .env>` (synthetic only).
4. Verify Arabic briefing, casebook search/filter, case dialog, document correction form validation, save event, stage change, analytical metrics and CSV export.
5. Switch to **English**: verify LTR navigation, form labels, rule explanations, status messages and analytics, without signing out or changing stored case state.
6. Switch back to العربية, refresh: verify the language preference persists; repeat in an independent browser profile to verify first visit defaults to Arabic.
7. Test 390px and 1366px widths, keyboard Tab/Shift+Tab/Escape and focus restoration, no clipped buttons, no unintended page-level overflow, and no unexpected console errors.
8. Collect genuine annotated screenshots, note any untranslated legacy data by event type, and record usability feedback from real Arabic-speaking staff without treating it as approved requirements.
