# 03 — UrmiNexus Public Marketing Website

**Experience:** X1 · **Primary audience:** prospective consultancy owners · **Blueprint:** `MKT-01` (P1), `MKT-02` (P2) · **Surfaces:** responsive public web.

The platform website introduces the product, not AIEC or any tenant's services. Its job is to make the product's real scope understandable and offer a direct entry to account creation or sign-in. It must not overpromise an ERP, automatic admissions, online payment, or an unapproved free service.

## 1. Information architecture and route behavior

```text
Public home
├── How UrmiNexus works (anchor or short product page)
├── Plans / pricing (published catalog, or truthful availability notice)
├── Privacy / Terms / Cancellation (approved policy pages)
├── Sign in ──> account sign-in
└── Create account ──> account registration
```

- The initial pilot does not need an elaborate blog, customer-story section, or lead-capture funnel. Navigation can begin with the essential routes and grow without rearranging the page.
- Pricing display is enabled only when the approved current plan record exists. If no public catalog is available, show “Plans and pricing are not published yet. See how to get started or sign in.” Do not invent ₹0/paid tiers, a “Buy now” button, or a checkout path. The pricing page follows `MKT-02` P2 scope; a truthful entry notice does not create a plan offer.
- Links to sign-up/sign-in are functional destinations at implementation; privacy, terms, and cancellation require approved copy before a public launch. Marketing copy cannot convert these into claims of existing legal compliance.

## 2. Screen MKT-01 — Platform home

**Wireframe:** [Design Board, X1 — Marketing](UrmiNexus-Design-Board.html#x1) (desktop, tablet and mobile rules). **Primary action:** Create your workspace. **Secondary:** Sign in.

### Desktop and tablet layout

1. **Header:** UrmiNexus wordmark on the left; Product, Plans, Policies or Resources links in the middle; Sign in and Create account at the right. The public header sits on a warm off-white surface with a subtle bottom rule. Do not put the staff workspace sidebar on the marketing page.
2. **Hero:** two-column editorial composition within the 1240 px content width. Left: short eyebrow (“For education consultancies”), an `h1` that describes the product in plain language, a one-paragraph value statement, primary CTA, and quieter sign-in link. Right: a clearly labelled **illustrative product preview** showing a lead queue and public-site draft state, not a customer's live data. Decorative composition may use a restrained accent line or paper-like panel, not a fabricated security seal.
3. **Problem-to-product strip:** three compact, outcome-focused statements grounded in the blueprint: one place for a website and enquiries; a clear next action for every lead; workspace isolation and explicit publishing. Each can be paired with a simple icon. Do not add invented performance percentages.
4. **Product walkthrough:** three vertically ordered or horizontally arranged modules: **Build your site**, **Turn enquiries into follow-ups**, **Keep access clear**. Each has a short explanation and an illustrative interface excerpt. The page should show enough detail for a reader to understand the workflow before signing up.
5. **Scope and trust note:** explain that publishing is an explicit step, draft and live content are distinct, and a pilot or plan limit is shown when it applies. No generic “bank-grade security” or compliance badges.
6. **Closing CTA and footer:** repeat the main action, with Sign in and available policy links. Footer identifies UrmiNexus and does not use a real consultancy's address or logo.

### Responsive changes

- **Tablet:** hero becomes a balanced single-column flow or a wider text column above the illustrative preview. Do not make the product mock-up an unreadable miniature; simplify it. Product strips become two columns or a vertical stack depending on available content width.
- **Mobile:** compact logo and Menu button in the header. Navigation opens a sheet with a clear Close action. Hero stacks headline → summary → CTA → preview. Primary CTA meets the 44 px target; the preview can crop a secondary region as long as its illustrative label remains visible. Remove nonessential decorative detail, not core copy or accessible labels. No document-level horizontal scrolling at 360 px.

### States and acceptance

| State | Design response |
|---|---|
| Default | Static approved marketing copy and working public links; no authentication required to read. |
| Plan/catalog unavailable | Plans link opens a concise unavailable notice with navigation back and approved contact path; no stale price or implied checkout. |
| Signup temporarily unavailable | CTA is replaced by “Registration is temporarily unavailable” with approved contact path and sign-in when appropriate; this is not a disabled button with no explanation. |
| Marketing content loading/error | Server-rendered core content does not depend on a spinner. If the catalog is fetched, show its local loading skeleton or unavailable notice without blocking the hero. |
| Out-of-policy content | Do not promise an unbuilt feature or future delivery date. Link to a neutral status/unavailable notice if a route is not yet approved. |

**Copy rules:** Headline can be “One website. Every next step.” Supporting copy must immediately explain that UrmiNexus is a website and enquiry workspace for education consultancies, not just a vague slogan. CTA labels must not imply a paid plan was purchased. A demo button exists only if a real approved demo path is implemented; a wireframe is not one.

**Related routes:** `MKT-02` pricing uses the same header/footer, an `h1`, plan comparison cards with billing interval, currency, inclusions, and authoritative availability; policy pages use a reading column and visible last-reviewed date. Cancellation is reachable before subscription activation only where a real subscription policy exists; never show a fake cancel control in the marketing mock-up.
