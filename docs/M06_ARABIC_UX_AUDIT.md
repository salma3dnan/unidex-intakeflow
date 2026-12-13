# M06 — Arabic UX audit (evidence-based)

**Scope:** existing staff `/`, student `/student`, and staff `/staff/publication-preview` in the M05 archive. No actual stakeholder session has taken place. Review performed against source text, HTML, CSS and localization contracts—not an accepted Chrome visual audit.

| Area | Source observation | Severity / action |
|---|---|---|
| Arabic default, English switch | `frontend/i18n.js`, `student-i18n.js`, `publication-desk-i18n.js` use Arabic as default, with `lang` and `dir` switching. Source and Node checks pass. | Verified in code; desktop/mobile rendering and screen-reader verification pending. |
| Mixed Arabic / Latin references | Staff case identity uses `<bdi dir="ltr">` for case code; student renderer sets `dir="auto"` on the reference and programme line. Arabic/English editor fields set input direction separately. | Source checked, real wrapping not yet verified. |
| Local dates | Shared `Intl.DateTimeFormat` requests Gregorian calendar and MYT for timestamps. Event dates and unknown dates have distinct labels. | Code-level check; participant comprehension and local timezone choice must be validated. |
| Publication preview safety | **M05 defect:** `preview()` set `previewed=true` after receiving the preview API response but **before** the asynchronous iframe confirmed that it rendered. The publish button could therefore become available after a broken iframe load. | **Medium — fixed in M06:** child frame reports successful rendering; parent verifies same origin, iframe window, case and revision, then unlocks a review checkbox. Explicit checked confirmation unlocks publish. Cross-origin/stale messages are ignored. |
| Unverified status clarity | M05 `student-view.js` showed the unconditional reassuring “no new action required” badge for `action_required=false` even if the stage or next step was unknown, except for an unknown requirement. | **Medium — fixed in M06:** when stage, next step or requirement is unknown, student sees “بعض المعلومات قيد التحقق؛ لم يُحدّد إجراء منك حاليًا.” This does not infer final outcome. |
| Student vs internal status | Published content is curated in `PublicationContent`, not projected from staff cases. Staff-only alerts remain on the internal side of Publication Desk. | Verified through existing API tests; truthfulness still requires human editorial review. |
| Buttons, validation and form state | Arabic labels are present for draft, preview, publish, withdraw; backend validates required bilingual fields. Save errors preserve user-entered form data in this code path. | Code-level check; keyboard/error UX not browser-verified. |
| Mobile typography and horizontal overflow | Responsive CSS exists at 800, 620, 430px breakpoints; font stack includes Arabic-capable system fallbacks and visible focus outlines. | **Unverified** without a usable browser. No claim of AA compliance or tested 390px layout. |
| Staff tab / modal focus | Main dialog script has a Tab trap and focus return logic; Publication Desk is a page, not a modal. | Source checked; keyboard acceptance must run in Chrome. |

**Editorial principles applied:** precise, non-promissory MSA; distinguish *recorded internal stage* from *student-published stage*; use neutral phrasing for missing or withdrawn information; never imply admission or visa approval. English text remains individually authored, not auto-translated.

## Remaining Arabic acceptance questions

1. Can a first-time Arabic-speaking staff member distinguish «حفظ مسودة» from «نشر للطالب» without guidance?
2. Do the published stage, required action and dates wrap correctly at 390px, including English institution names and an `IF-0001` reference?
3. Does keyboard focus move logically between the bilingual fields, preview iframe, review checkbox and publish button?
4. Does an invalid bilingual requirement show a comprehensible error without erasing input?
5. Can the student summarize the published status and next step accurately in their own words?

These are **pending human/browser tests**, not observed outcomes.
