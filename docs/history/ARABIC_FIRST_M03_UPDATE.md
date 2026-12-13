# M03 addendum — Arabic-first internal staff workspace

**Status:** implemented in this isolated revised source, **not yet deployed to the user's Windows M03 installation**. This is a staff operations tool, **not a student portal**. Arabic and English student-facing experience remains a *future hypothesis awaiting discovery and authorization*.

## Architecture

- `frontend/i18n.js`: first-visit `ar` default; `en` alternative; separate message catalogs, workflow-stage/document/task glossary, rule-code translation from structured evidence, event-history message composition, error translation, and Gregorian/Malaysian-time formatting.
- `frontend/index.html`: server-delivered Arabic-first, RTL, accessible static shell with separate language switches on sign-in and masthead. English proper nouns/credentials retain independent LTR direction where needed.
- `frontend/app.js`: client templates use language messages and domain labels; updates, CSRF, navigation, case history, analytics, and CSV routes are unchanged. Switching language rerenders active view; case-form drafts are preserved if a switch is invoked with a dialog open. Preference remains local to this browser via `localStorage` key `intakeflow.locale`; it is **not** a persistent server-side staff profile setting.
- `frontend/styles.css`: keeps Departure Desk colors and editorial character, uses Arabic-capable system font fallbacks (Noto Sans Arabic, Segoe UI, Tahoma); direction-sensitive borders, rails, timeline, dialog placement, responsive scaling and horizontally scrollable tables. No bundled font binaries or external network dependency.
- `backend/intakeflow/attention.py`: additive structured evidence (`task_title`, `document_label`, `days_to_intake`, `stage_age_days`, `review_threshold_days`) supports reliable localized explanations while preserving existing API keys and business rules.
- `backend/intakeflow/main.py`: serves new `/assets/i18n.js` as a local static asset. Backend authorization, event storage, rules, migrations, and analytics unchanged.

## Translation scope

Translated: login and help, sign-out, all navigation, briefing and horizon, routine progress, casebook and search/filter, case detail modal, document status and correction reasons, tasks, stage update, evidence-linked attention messages, chronological event descriptions from known typed payloads, analytics including limitations, export UI, empty states, client errors, server validation error classes, accessible names, and status announcements.

Deliberately kept as original values: fictitious student aliases and fictitious institution names, record codes, usernames, and free-form notes or staff-entered reasons. Each is *data*, not an English-only UI label. Unknown legacy event types display their stored message with a localized preamble rather than falsely reconstructing them. CSV exports remain language-neutral audit data for Power BI and downstream validation.

## Targeted verification (isolated runtime)

Run from the project root:

```shell
python -m pytest backend/tests -q
node --check frontend/i18n.js
node --check frontend/app.js
node scripts/locale_smoke.cjs
node scripts/render_locale_smoke.cjs
```

The Playwright test `scripts/browser_smoke.py` exercises default Arabic, login/validation, briefing, dialog focus trap and updates, history and stage, analytics export, English switch, logout, and 390px mobile RTL/LTR. On successful execution it captures **genuine screenshots** in `screenshots/`. The isolated environment blocked browser navigation with `net::ERR_BLOCKED_BY_ADMINISTRATOR`; no browser screenshots are bundled and no browser acceptance is claimed here.

## Windows deployment procedure (preserves existing M03 database)

1. Do not overwrite the existing `IntakeFlow_Milestone_03` folder or its SQLite demo database. Extract the updated ZIP to a **new folder** (e.g. `IntakeFlow_M03_Arabic`).
2. Open a new PowerShell window from the new `IntakeFlow` root. If port 8008 is occupied by the old demo, stop the specific old running server with `Ctrl+C` in its terminal. No database copy or deletion is required.
3. Run one command at a time; verify each prompt returns before pasting another:

```powershell
Unblock-File -Path .\scripts\start-local.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\start-local.ps1
```

4. Open `http://127.0.0.1:8008`; if the browser used a previous language choice, press the language switcher to return to العربية (or clear *only* this site's `intakeflow.locale` key). For a clean first-visit test use a new browser profile/incognito.
5. For screenshot/keyboard acceptance in a **fresh isolated demo DB**, start another PowerShell from the same project directory and run, separately:

```powershell
Unblock-File -Path .\scripts\verify-local.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\verify-local.ps1
```

This verification script deliberately **modifies a synthetic case**. Do not run it on any demo DB you want preserved unchanged. Backend tests use isolated fixtures; the browser workflow updates IF-0001 of the running server.

## Still pending

- Actual Chromium keyboard/mobile/overflow/console acceptance and screenshots from the authorized Windows machine.
- Validation with Arabic-speaking staff for natural wording, screen-reader language-switch announcements, Arabic-capable fonts on target computers, and use of Gregorian-date conventions.
- Unicode and bidi UX testing for real mixed-language institution names, phone numbers, email addresses, and long user-entered notes (no such fields are part of the current staff UI).
- Translation of *unknown custom legacy events* cannot be guaranteed using the limited historical payload; fallback deliberately shows verbatim recorded messages.
- Arabic/English CSV headers and fully localized printed reports are **not** part of this small milestone. Raw data export remains unchanged for reproducible analytics.
- Student portal remains out of scope. UNidex requirements are still unvalidated.
