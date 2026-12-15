# User acceptance test plan

Who runs it: the owner and one or two trusted testers. Use synthetic data only (invented names and test email inboxes). Run it on the staging URL in both Arabic and English, on a phone and on a computer. For each test, mark Pass or Fail and add a note.

## 1. Smoke (5 minutes)

| # | Step | Expected |
|---|---|---|
| 1.1 | Open `/api/ready` | `{"status":"ready"…}` |
| 1.2 | Open `/` | Yellow staging banner, Arabic, logo and mascot unchanged |
| 1.3 | Switch to English, reload | Stays in English; layout is LTR |
| 1.4 | Open `/no-such-page` | Branded "page not found" in the current language |
| 1.5 | View `/robots.txt` | `Disallow: /` (staging) |

## 2. Public research pages

| # | Step | Expected |
|---|---|---|
| 2.1 | `/universities`: filter by state = Selangor, type = public | Only matching institutions; every fact has a source link |
| 2.2 | `/programmes`: search "computer", level bachelor, sort by lowest fee | Results from UM, UTM, USM, UMPSA, Monash, Heriot-Watt and XMUM; programmes with no published fee show "not confirmed" |
| 2.3 | Add 3 programmes to compare → `/compare` | Side-by-side table; non-MYR fees (USM, in USD) shown as published, not converted |
| 2.4 | `/fees` with student type "Malaysian" | Only programmes with a verified local fee |
| 2.5 | `/intakes` | Months with verified intakes only (mainly UTM); application windows shown where published |
| 2.6 | `/eligibility`: GCC secondary certificate, IELTS 6.0, field Computing | Three groups (confirmed / possible / needs information) with a reason for each |
| 2.7 | Check 5 random fees against the source link | Values match the official document |

## 3. Student account

| # | Step | Expected |
|---|---|---|
| 3.1 | Staff sends an invitation; student registers with it | Account created; no registration without an invitation |
| 3.2 | Request email verification | Message appears in the staff email outbox (SMTP is off on staging) |
| 3.3 | Forgot password with an unknown email, then a known one | Same message both times |
| 3.4 | Fill in the profile → recommendations | Groups as in 2.6 |
| 3.5 | Save 2 programmes and request help applying for one | Status "Received by UNidex"; wording never claims submission to the university |
| 3.6 | Request the same programme again | Refused politely |
| 3.7 | Give and withdraw consent | Recorded with a timestamp |
| 3.8 | Delete the account (password + DELETE) | Logged out; login no longer works |

## 4. Staff

| # | Step | Expected |
|---|---|---|
| 4.1 | First admin via `/setup` with the token | Works once; a second attempt is refused |
| 4.2 | Admin creates a staff user | Staff member cannot see admin analytics or the outbox |
| 4.3 | Applications: set "information requested" with a message | Student sees the status and message (and an email is queued if verified) |
| 4.4 | Research: propose a fee change as staff A; approve it as staff A | Refused (four-eyes) |
| 4.5 | Approve it as staff B | Change applied, and an audit entry shown |
| 4.6 | Excel export, edit one row, import | Creates proposals, not direct edits |

## 5. Privacy and security

| # | Step | Expected |
|---|---|---|
| 5.1 | Log in as student A; open student B's application id in the URL | Not found |
| 5.2 | 10 wrong passwords | Rate-limited |
| 5.3 | Try a document upload | Disabled message |
| 5.4 | Read `/privacy` | Draft policy, clearly marked as pending legal review |

## 6. Accessibility

| # | Step | Expected |
|---|---|---|
| 6.1 | Keyboard only: Tab through the home page, programmes and login | Focus is visible; all actions are reachable |
| 6.2 | VoiceOver (iPhone) or TalkBack on `/programmes` in Arabic | Headings, filters and results are announced in Arabic |
| 6.3 | Zoom to 200% on desktop | No content is lost |

Sign-off: name, date, Pass/Fail per section, and blocking issues.
