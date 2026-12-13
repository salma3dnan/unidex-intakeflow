# M06 — Reproducible real Chrome acceptance on Windows

**Status: not executed in this isolated environment.** Desktop Commander device “Salma” was offline; previous Chromium attempts failed with `ERR_BLOCKED_BY_ADMINISTRATOR`. These instructions are for a person operating **a disposable synthetic local installation**. No screenshot should be represented as tested until actually captured.

## Preparation

1. Extract M06 in **a new folder**. Preserve M05 and all existing `.db` files. Do **not** copy an older DB into the new folder.
2. Stop only the old IntakeFlow server listening on port 8008. In the new folder run `Unblock-File -Path .\scripts\start-local.ps1`, then `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\start-local.ps1` in PowerShell, **one line at a time**.
3. Check `Uvicorn running on http://127.0.0.1:8008`; open that address in Chrome. Use a separate incognito/student profile for the student role, not the same staff browser session.
4. Record Chrome version, Windows version, screen width/zoom, date/time, database freshness, screenshot file names, tester role and whether the data is strictly synthetic.

## Seven required checkpoints and exact capture list

| ID | Screen | Action/evidence to record | Suggested genuine screenshot |
|---|---|---|---|
| 01 | Arabic staff login (`/`) | Arabic heading and field labels, focus visible, incorrect password displays Arabic error; valid `demo.admin` login works | `01_staff_login_ar.png` |
| 02 | «ملخص اليوم» | At least one exception has a reason/action and normally progressing cases are distinguished | `02_briefing_ar.png` |
| 03 | «تفاصيل الطلب» | Open case `IF-0001`; document and history can be read; internal change records an event without appearing to student | `03_case_story_ar.png` |
| 04 | «مكتب النشر» | Edit bilingual draft, save; publish **disabled** before preview. Open preview, verify actual student content; checkbox appears enabled **only after frame renders**. Check it and publish intentionally | `04_publication_preview_ar.png` |
| 05 | Student portal (`/student`) | Login `demo.student1` in independent session; see latest published stage, action, requirement, and published date; no internal alerts or private notes | `05_student_published_ar.png` |
| 06 | English | Change staff and student screens to English; assert `html[dir=ltr]`, normal button text and mixed Arabic/English partner/reference display | `06_student_en.png` |
| 07 | Mobile student portal | Chrome responsive emulation at **390×844** and **360×800**; check RTL navigation, forms, scroll, no horizontal overflow, visible next step | `07_student_mobile_ar.png` |

## Negative paths and accessibility

- Keyboard-only: Tab through login, staff navigation, case dialog and its focus trap/return, publication inputs, iframe and review checkbox, student logout. Record initial/final focus and any trap/invisible focus.
- Invalid publication: mark a requirement `needed` but uncheck student action and save. It must refuse publishing and preserve entered values for correction.
- Blocked preview: block `/api/cases/1/publication/preview` in DevTools and confirm publishing remains disabled with a clear message. Restore it afterwards.
- Multiple tabs: save from tab A, alter revision from tab B, then publish stale A; it must reject with conflict (409) and no duplicated release.
- Correction/withdrawal: publish correction, check version history; withdraw with reason and confirm student sees a neutral withdrawn notice instead of stale content.
- JS console: note any uncaught exceptions. Network tab: confirm student endpoints never include `case_events`, staff notes, delay assessments, draft contents, private audit actors.
- Check that the page/document width does not exceed viewport by more than 2px at 360px, 390px, 768px, 1366px; inspect labels, buttons, focus outlines and Arabic/English mixed wraps.

Record **Pass / Fail / Blocked** for each item and an actual screenshot or console recording. Do not mark unobserved behavior as passing.

## Automated browser path (optional; edits case 1)

On a disposable test database only, install test requirements and Playwright Chromium, and run `scripts/publication_browser_smoke.py` against the running local synthetic server. That script performs actual clicks and writes screenshots only after successful browser navigation; it was **not** executed successfully in this container. `scripts/verify-local.ps1` intentionally skips browser actions by default. See README for usage.
