# M10 — Competitor analysis (YourUni) and UNidex information architecture

Date: 13 December 2026. YourUni is used as a **UX and product benchmark only**. No code, text, layouts, images or branding were copied.

## 1. What YourUni does (observed structure)

Sources: `en.your-uni.com` homepage, `/university-list`, `/course-list`, `/service-list` and `/contact-us`, reviewed via web fetch on 13 Dec 2026.

| Area | What we observed | Why it works for students |
|---|---|---|
| Navigation | Five top-level items: Universities, Courses, Language Centers, Blog, Contact. Search icon, currency selector, mobile menu. | The items match the questions students actually ask ("where?", "what?", "English first?"). |
| Homepage | Hero with a one-line value proposition; services; testimonials; counts of universities/courses/English centres; "Why Malaysia" intros; blog; closing "Need help?" CTA with university logos. | The first screen says who it is for (international students in Malaysia) and what they do. |
| Course discovery | Sidebar filters: title search, level, field of study, state, intake month, offer-letter fee; sort by tuition; cards show programme, university, tuition/year, duration, intakes; Compare, Apply Now, Ask Us. | Faceted search with plain labels and a consistent card shape lets students scan quickly. |
| University discovery | Name search, level, field, location, offer-letter fee; cards show logo, name, city, fee status, number of courses; paginated; detail pages at `/university/{slug}`. | Every listing leads to one detail page and two clear next actions. |
| Services | Nine cards, each with image, title, "from MYR x / unit", prose description, "Learn More" and "Purchase Now". Note that services are free for private-university students. | Pricing is up front; each service has a next step. |
| Enquiry | WhatsApp widget with named representatives, email, "Contact us" page with phone numbers and office address, "Need assistance?" banners. | Help is never more than one click away. |
| Trust | Student testimonials with names, statistics (universities, courses, centres, "1,500+ students"), university logos. | Social proof — but only credible when genuine and verifiable. |

## 2. Ideas worth adapting for UNidex (original implementation)

1. **Intent-based navigation**: Universities · Study options · English courses · Services · Study in Malaysia guide · Contact. Account access is separate and secondary.
2. **Faceted discovery with plain filters** (search, type, state, level, field) that update a result count, can be reset in one click, and keep state in the URL so results can be shared.
3. **One consistent card shape** for institutions and study options, with exactly two actions: *View details* and *Ask UNidex about this*.
4. **Side-by-side comparison** of up to three institutions (type, location, levels, study areas, official website).
5. **Services explained as a journey**: for each service — what it includes, who it is for, how it works, what to do next.
6. **Persistent enquiry path**: every page ends with an enquiry CTA; the enquiry form pre-fills the institution or service the student was looking at.
7. **A structured "Study in Malaysia" guide** that separates UNidex guidance from official university and government decisions.

## 3. Ideas deliberately **not** adopted

| YourUni pattern | Decision for UNidex | Reason |
|---|---|---|
| Tuition per year, intake months, offer-letter fees on cards | Not shown; cards say "confirmed during consultation" | We have no verified, current fee or intake data. Inventing it would mislead students. |
| "Apply Now" buttons | Replaced by "Ask UNidex about this" | UNidex does not submit applications through this platform; the button must not imply it does. |
| Testimonials, "1,500+ students", institution logos | Not included | No authorised testimonials or verified outcomes exist. Logos of institutions imply partnerships we cannot verify. |
| Service prices and "Purchase Now" | Not included | No approved price list; online payment is out of scope. |
| Currency selector, WhatsApp widget with named staff | Not included | No pricing to convert; no verified staff contact numbers. A WhatsApp number can be added once UNidex supplies one. |

## 4. UNidex information architecture (M10)

```
/                     Home — who UNidex helps, services, journey, discovery entry points, enquiry CTA (mascot appears here only)
/universities         Institution discovery: search + filters + compare (up to 3)
/universities/{slug}  Institution profile: facts, study levels, study areas, official link, ask CTA
/programs             Study options: institution × study area × level, with indicative durations
/english              English-language centres in Malaysia
/services             UNidex services as a step-by-step explanation
/guide                Study in Malaysia: 9 stages from choosing to arrival
/faq                  Frequently asked questions
/contact              Enquiry form (stored securely; staff triage in the workspace)
/privacy              Privacy notice for enquiries and accounts (requires UNidex legal review)
/login, /register     Unified sign-in; registration with a personal invitation from the team
/student              Student portal: status, next step, published updates, guidance, contact
/staff                Staff workspace: briefing, cases, enquiries, student accounts, analytics, publication desk
```

### Catalogue data policy
- Institution facts (name, type, city/state, official website, broad study levels and areas) were taken from the institutions' own websites and public directories and are labelled with a "last checked" date.
- Study levels and areas are **examples**, not a full programme list; each profile links to the official website.
- Durations on *Study options* are labelled as **indicative ranges** typical of Malaysian higher education, to be confirmed per programme.
- Fees, intakes and entry requirements are **not published** until UNidex supplies verified, dated figures.
