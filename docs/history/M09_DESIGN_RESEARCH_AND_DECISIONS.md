# M09 — UNidex design decisions (proposed, not customer-approved)

## Brand source
Source: `UNidex_IntakeFlow_M09_Brand_Source_Pack.zip`, inspected 2026-11-21. The original supplied UNidex logo is preserved at `frontend/brand/UNidex_official_logo_user_supplied.jpg` and the user-supplied mascot at `frontend/brand/UNidex_mascot_user_supplied.jpg`. No new logo or illustration was generated. The mascot appears on the welcome page only. Do **not** publish the assets without authorization.

## Two original directions evaluated using these assets

| | A: UNidex Service Counter — **selected** | B: UNidex Blue Compass — not selected |
|---|---|---|
| Composition | White surfaces, concise blue type-led entry, service-first actions | A large royal-blue image field, compact floating white entry strip, gold wayfinding number system |
| Logo & mascot | Original logo fixed in white navigation; original mascot in welcome whitespace only | Original logo on a white contrasting panel inside a large blue surround; mascot in a separate white column |
| Palette | `#00468B`, `#FFFFFF`, `#F5F8FC`, `#263238`, accent `#EBB000` | `#00396F`, `#00468B`, `#FFFFFF`, `#EBB000`, neutral `#EEF3F8` |
| Navigation | Obvious student actions, single login, staff access secondary | Stronger branded landing billboard, quieter left-edge service list |
| Strength | Primary CTA above fold on mobile, high text contrast, no decor competing with form | Highest immediate color recognition for marketing |
| Tradeoff | Slightly restrained welcome surface | Large blue blocks can fight Arabic text hierarchy, harder to fit CTA above fold at 360px |

We selected A using *action-finding time*, Arabic reading comfort, mobile CTA location, and reduced visual decoration. This choice is a design hypothesis; no stakeholder user interviews have validated it yet.

## Human-designed sources reviewed

- [GOV.UK Design System — Error message](https://design-system.service.gov.uk/components/error-message/): preserve entered values, show specific guidance beside form errors, and give errors accessible names.
- [GOV.UK — Recover from validation errors](https://design-system.service.gov.uk/patterns/validation/): clear error feedback and error focus.
- [Nielsen Norman Group — Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/): delay secondary options until needed; M08 Publication Desk disclosure is retained.
- [Nielsen Norman Group — Reduce Cognitive Load in Forms](https://www.nngroup.com/articles/4-principles-reduce-cognitive-load/): group related fields and avoid asking unnecessary questions up front.

No branded screens or artwork were duplicated.

## Design tokens

| Purpose | Token |
|---|---|
| Primary | `#00468B` Royal Blue |
| Interactive hover | `#00396F` deep blue |
| Accent | `#EBB000` golden yellow; dark text only if used as a fill |
| Main text | `#263238` slate |
| Subtle text | `#566578` |
| App background | `#F5F8FC` |
| Surface | `#FFFFFF` |
| Border | `#DCE4EE` |
| Critical | `#8D2D22` with pale red container |
| Headings | Alexandria 700, responsive 27–50px at product entry, 24–36px in workspace |
| Body/UI | Tajawal 400–800, 16–17px text, 14–16px labels |
| Spacing | 4, 8, 12, 16, 24, 32, 48px |
| Corners | 8px inputs/buttons; 12–16px auth panels; tables remain square-edged |
| Focus | 3px gold outline, 3px offset; high-visibility keyboard focus |

Alexandria and Tajawal are Google Fonts under the SIL Open Font License 1.1. The implementation uses Google Fonts CSS and system fallbacks; **no font binaries are bundled**. Font availability depends on Google Fonts access; offline fallback must be visually reviewed separately.

## Current functionality / unvalidated scope

All information is synthetic. The new registration state means **account created / team review pending**; it does **not** mean university application submitted, documents verified, or email ownership proven. Service interest is collected only for triage, not a definitive automated admissions checklist. UNidex may validate service-specific workflows and arrival readiness later; not implemented in M09.
