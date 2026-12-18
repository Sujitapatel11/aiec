# 07 — Public Consultancy Websites

**Experience:** X5 · **Audience:** prospective students, guardians, and referrers · **Blueprint:** `PUB-01`–`PUB-03` (P0), `PUB-04` and `PUB-05` (P1); shared registry `WBL-01`, `WBL-04`, `WBL-06`, `WBL-07`.

Each consultancy gets a recognisable public site on a shared renderer. A visitor sees the consultancy's approved brand and **only its published snapshot** — never another tenant's site, a draft, a protected preview, or staff controls. The examples on the design board are fictional and do not reproduce AIEC's current website.

## 1. Tenant-brandable public shell

- **Identity:** the tenant logo or legible fallback wordmark sits in the header; site title and page title are set in the document metadata. Footer shows approved tenant contact/privacy information and a restrained **Powered by UrmiNexus** attribution where approved.
- **Theme:** tenant brand, secondary, surface and text tokens, allowed fonts and density affect only the public site, its protected preview, and optionally the approved student portal header. The UrmiNexus staff sidebar does not adopt tenant colours. Focus, error and warning colours remain safe and recognisable regardless of tenant theme.
- **Navigation:** horizontal logo, 2–5 tenant links and primary **Enquire** or **Book a conversation** CTA at wide widths. On mobile, Menu opens a full-width sheet with large links, current-page indicator, and a way back to the enquiry CTA. Navigation labels come from published content, not internal product terms.
- **Hierarchy:** one clear `h1`, short lede, programme cards or other approved sections, an explicit primary enquiry action, and a concise footer. Whitespace, editorial typography and a few well-chosen imagery blocks carry the design. Avoid stuffing every module into one screen.
- **Media:** approved images have author-provided meaningful alternative text or are marked decorative where appropriate. Missing media uses a deliberate design-safe placeholder, not a broken icon. Avoid text baked into images where equivalent accessible text is required. Public performance and contrast are checked against representative mobile conditions in the future release.
- **No staff features in public nav:** no Leads, Follow-ups, Members, or admin links. No public attachment upload. Any contact data shown is approved public business contact information, not a CRM contact.

## 2. Screen PUB-01 — Published home and content pages

**Wireframe:** [Design Board, X5 — Public consultancy websites](UrmiNexus-Design-Board.html#x5) shows two distinct tenant themes at desktop and phone widths.

### Page composition

1. **Header:** tenant identity and visible nav. The primary CTA is reachable by keyboard and present without scrolling past a hero overlay.
2. **Hero section:** short promise relevant to the consultancy's services, supporting copy, primary CTA leading to its enquiry area, and optional secondary “Explore programmes” anchor. An editorial image, abstract panel or programme preview is optional. If no image is supplied, text and deliberate colour/whitespace carry the composition.
3. **Programmes/services:** two or three readable cards or rows with a programme title and short summary. Optional imagery or icons support the title; no unverified accreditation badges, income promises, or invented outcomes. A tenant can hide a section without losing the draft content.
4. **Information section:** an image/text or feature-list module as chosen. On mobile, stack image and text in reading order; no absolutely positioned text that overlaps small-screen copy.
5. **FAQ or reassurance section:** use real disclosure controls with a visible state. Avoid a carousel where all items can simply be read; if a tenant selects an allowed testimonial, it should be represented as authored content, not a platform endorsement.
6. **Enquiry section:** accessible form summary with labelled fields and clear consent. If the form is disabled, show a read-only explanation and approved alternate contact path, never an enabled input with no outcome.
7. **Footer:** public contact, relevant policy links, and the small UrmiNexus attribution. Long contact strings wrap rather than pushing the page wider.

### Public site responsive behavior

| Region | 360 px mobile | 768 px tablet | 1440 px desktop |
|---|---|---|---|
| Header | Logo and Menu button; nav in accessible sheet | Logo, fewer nav links, Enquire CTA | Logo, full short nav, CTA |
| Hero | One column: heading, body, CTA, then optional image | One column or constrained split without tiny type | Text and image columns within a 1240 px bound |
| Programme cards | Stacked rows | Two columns where content fits | 2–3 cards, controlled width and readable copy |
| Enquiry | Full-width inputs, grouped fields, action below | 560–720 px form column | Centered form or side-by-side context and form |
| Footer | Stacked links and contact details | Two-column footer where useful | Horizontal groups with spacing |

**States:** a page with no content after a section is hidden should not leave an empty white block; it may be omitted only as permitted by the published registry. Draft-only hidden pages are not linked. Loading for a slow media item reserves its space and uses a graceful placeholder; layout must not shift unpredictably. A missing optional asset does not hide the tenant's contact path.

## 3. Screen PUB-02 — Enquiry form and confirmation

**Primary action:** **Send enquiry**. **Secondary:** back to relevant content or approved public contact route.

- **Fields:** full name, email and/or phone as configured, interest, free-text message, consent if required. Labels are persistent and examples are useful without pretending to collect unnecessary sensitive data. Do not ask for identity documents or immigration information by default. Do not display CRM owner/stage or staff-only fields.
- **Submission:** server-resolved site/form context; form status checked before write. The user can see in-flight state, no duplicate clicks, and input is preserved on validation/network failure. Errors appear by field with a summary near the submit action; use text and icon in addition to colour. The browser must not allow a tenant/owner ID field to redirect intake.
- **Success:** replace or focus a clearly labelled success region: **“We received your enquiry.”** State what happens next accurately, e.g. “The consultancy will review it and contact you using the details provided.” Do not say “A counsellor contacted you.” If a reference is genuinely returned, display it as a reference, not an internal database ID.
- **Unavailable:** disabled form is read-only with reason such as “Enquiries are temporarily unavailable. Use the contact details below.” The approved alternate route is optional and must be real. Do not imply a submit button worked.
- **Validation and rate limits:** “Check the highlighted fields” and inline messages for invalid email or missing name. Rate limit uses plain wording, e.g. “We couldn't send this right now. Wait a moment and try again.” If a second request repeats the same attempt, ensure it does not create uncontrolled duplicate leads. Never show a success state after a failed write.
- **Mobile:** a single-column form with 16 px or larger inputs, autocomplete where appropriate, native input modes, and a button below with enough space from the safe area. Success does not disappear before being announced or scrolled into view. Preserve valid values through error and retry.

## 4. Public edge states and indexing

| Screen/state | Wireframe | Response and wording |
|---|---|---|
| **PUB-03 — Protected draft preview** | [Builder preview and publication rules](06-Website-Builder.md#5-screen-wbl-04--preview-history-publish-and-rollback) | Protected view with a persistent **Draft preview · not public** strip and **Back to editor** if authorised. No indexing; not mixed with the public snapshot. A failed capability shows a neutral unavailable page. |
| **PUB-04 — Unknown route / 404** | `board-public-states` | Branded to the resolved tenant where safe. “We couldn't find that page.” Links to home and approved enquiry route. Correct 404 status; never leak another tenant or stack trace. |
| **PUB-05 — Unpublished / suspended / unavailable** | `board-public-states` | Neutral, non-disclosing platform state with no tenant contact content, draft, or administrative detail. “This website isn't available right now.” No reason that discloses private status unless the approved policy calls for it. Unknown host returns a safe not-found state. |
| **PUB-06 — Redirect** | Text specification | Approved same-site redirects go directly to the intended public path; no open redirects or unsafe preserved parameters. A target deleted/hidden falls back to the branded 404. |

Indexing is explicit: preview, unpublished and private routes are excluded from public search and sitemap. A published tenant may enable indexing only under the approved `PUB-04` capability; a tenant setting must not globally block search engines for other sites. Canonical URL, metadata, robots and sitemap are per resolved host. Custom domains activate only after DNS ownership and certificate readiness, with the same published content as the platform site. These public-site states are not interactive demo claims in the static wireframe.
