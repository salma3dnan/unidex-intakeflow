# Design research & decision record (ADR-UX-001)

**Date:** 2026-11-20. **Method:** Desk research from the public reference sites named in the directive; not a user study, design audit of logged-in products or usability test.

## Transferable patterns, not visual copying

| Source | Observed/design principle | Application to IntakeFlow |
|---|---|---|
| [Linear](https://linear.app/) | Quick movement between a task, its properties and history; friction reduction | Open case from a compact, prioritized line item instead of a page of KPIs |
| [Front](https://front.com/) | Handoff context and full customer interaction history | Case Story preserves next action and a dated event record |
| [Airtable](https://www.airtable.com/) | Interfaces designed around a team's task rather than raw tables | Briefing and Casebook are separate work modes |
| [GOV.UK Design System](https://design-system.service.gov.uk/) | Plain-language forms and consistent reusable patterns | Explicit field labels, reasons for change and clear validation feedback |
| [NN/g 10 Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) | Visible system state; recognition over recall; error recovery | Status text, no hidden icon-only navigation, explained attention rules |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Testable accessibility criteria for contrast, focus, keyboard and perceivability | Visible keyboard focus, text+color status, responsive layouts; automated WCAG audit pending |

These are *design interpretations*, not claims that referenced products directly endorse our choices.

## Two original directions

**A. The Departure Desk (selected):** warm uncoated paper backdrop `#F6F3EC`, editorial serif headings, deep forest `#274E40` for controls, warm ink `#23342E` for text, muted green `#506159` for metadata, terracotta `#A4482F` for high urgency, amber-brown `#78571A` for watch states; fine dividing rules and restrained status marks. Staff can scan down urgent records and over to the intake horizon.

**B. The Operations Ledger (rejected for MVP):** navy `#243746`, cool porcelain `#EDF2F5`, ochre `#85601B`, modern grotesk headings, denser grid tables, vertical section ticks. May scale better for high-volume processing; less effective at introducing an approachable case narrative to first-time nontechnical users.

## Selection criteria
A wins on orientation for novice operators, reading continuity, ease of seeing exception evidence and available next steps. B may be preferable if a validated staff observation finds hundreds of daily cases and frequent keyboard-only table operations. Choice remains a hypothesis until usability research.

## Tokens and layout
- Spacing: 4 / 8 / 12 / 16 / 24 / 32 / 48px increments; rhythm based on whitespace and separators, not repeated rounded cards.
- Typography: Georgia for editorial headings, Arial/Helvetica/system for operations and forms (no external font dependency).
- Corners: mostly 3–4px. Borders `#D9D8CD`, dense text `#23342E`.
- Urgency communicates by descriptive words + optional color + evidence, never color alone.
- Navigation: three labeled tabs, all actionable. Case drawer has Escape, close control, basic keyboard focus trap, `role=dialog` and heading.
- Motion: no ornamental animations; honors reduced-motion preference.
- Desktop grid: briefing priority list + narrower intake horizon; stacks at <=1100px. Mobile stacks the whole workbench.

## Calculated contrast checks (WCAG relative luminance ratio)
- Main ink `#23342E` on paper `#F6F3EC`: **11.83:1**.
- Muted ink `#506159` on paper: **5.93:1**.
- Forest `#274E40` on paper: **8.42:1**.
- Rust text `#A4482F` on rust-light `#F8E9E3`: **5.01:1**.
- Gold text `#78571A` on gold-light `#F8F0DF`: **5.83:1**.
These sampled text pairs pass 4.5:1, but this is not an exhaustive token or state audit.

## Gaps before WCAG 2.2 AA claim
Real browser keyboard test; screen reader checks; automated contrast check; focus after async updates; error handling without native `alert`; resize/zoom tests; colorblind visualization. No conformance claim is made in milestone 01.

## Color caution
There is no universal psychological effect assigned to forest, terracotta or ivory. Palette was selected for semantic differentiation, clarity, restrained density and compatible readable contrast, subject to audit.

## Milestone 02 usability refinements (implementation only)

- Each priority case includes the triggering explanation **and** a suggested next action, reducing the need to open every case merely to learn why it matters.
- Cases without current rule-based exceptions appear in a clearly separated normal-progress section. "No alerts" does **not** imply an approved admission/visa outcome.
- Case Story displays actor and time, with a transition reason shown separately from stage labels; consistent text labels support status comprehension beyond color.
- Evidence ledger has a restrained, four-case, one-per-case proposed review queue and a current document-status frequency table; avoids extra decorative charts and false statistical inference.
- Blocking `alert()` dialogs were replaced with inline error regions; changing a form does not clear it after a server-side validation error.
- The proposed writing aims at nontechnical staff: "Save status", "Mark complete", "Reason for change" rather than internal model terminology.
- Accessibility and viewport behaviors are **not verified** until the [manual browser protocol](MANUAL_BROWSER_VERIFICATION.md) is performed in an unrestricted browser. No WCAG conformance or user-study conclusion is claimed.
