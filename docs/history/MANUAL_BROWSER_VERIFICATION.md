# Reproducible browser verification procedure — NOT YET RUN IN AN ACCESSIBLE BROWSER

The isolated environment's Playwright Chromium is blocked at `page.goto` (`net::ERR_BLOCKED_BY_ADMINISTRATOR`). This is a *manual acceptance script* for a trusted Windows laptop, not evidence of a passed browser test.

**Preconditions:** synthetic new/demo database; local server reachable at `http://127.0.0.1:8008`; latest migration applied; separate staff and admin demo accounts; current Chrome/Edge. Do not use actual student records. Use temporary profiles for repeatable checks.

| Step | Action | Expected observable outcome | Actual / evidence |
|---|---|---|---|
| 1 | Open app and press Tab repeatedly | Skip link, labeled username/password and sign-in button receive visible focus | Not tested |
| 2 | Sign in with incorrect password, then correct password | Inline error first, input retained, then briefing loads | Not tested |
| 3 | Review the briefing and note urgent cases plus `Moving without an exception` | Reason, proposed next action, normal-progress list and synthetic disclaimer visible | Not tested |
| 4 | Open case `IF-0001` and note requirements and Case Story | Correction alert, responsible staff, most-recent-first timeline, labels for controls | Not tested |
| 5 | Change transcript status to **correction** but omit reason; submit | Clear validation error, existing form selection retained | Not tested |
| 6 | Set transcript to **verified** and save | Correction alert disappears; appended status-change entry with actor/time; feedback visible | Not tested |
| 7 | Complete overdue follow-up, then change stage to adjacent stage with reason | Task signal clears; two auditable events; new stage shown | Not tested |
| 8 | Close dialog by Escape, inspect briefing then Evidence ledger | Changes reflected without reload; decision queue and stage exit count updated | Not tested |
| 9 | Export CSV | CSV downloaded; includes event IDs/case codes but no aliases, passports or files | Not tested |
| 10 | Navigate with keyboard, including dialog Shift+Tab / Tab loop | Focus remains inside open dialog; closing restores opener; each action is operable | Not tested |
| 11 | Repeat steps at 1366×768 laptop and 390×844 mobile sizes | Text readable; no page-level horizontal overflow; forms usable without overlapping | Not tested |
| 12 | Check DevTools Console and Network throughout | No uncaught JS errors, failed requests, leaked credentials, or unsafe document contents | Not tested |
| 13 | Sign in as `demo.staff`; attempt admin case ID `/api/cases/1` | Access denied; only assigned cases/analytics/exports visible | Not tested |
| 14 | Sign out; revisit briefing or reload | Session deleted and new login required | Not tested |

**Screenshots to capture if checks succeed:** login, briefing, Case Story before/after, Evidence ledger, mobile briefing. Screenshot filenames must come from the running app; never use generated mockups. Record browser build, viewport, console output, commands and any failures in `docs/QA_EVIDENCE.md`.

**Known issues to look for:** concurrent editing on SQLite is not guaranteed serialized; browser-specific accessibility needs human testing; existing M01 SQLite database may be unversioned and must be manually reviewed before migration.
