# UrmiNexus — UX Architecture and Visual Design System

**Version 1.0 · 17 December 2026 · Design specification for review**

This package translates the approved UrmiNexus product blueprint into seven user experiences. It is a design, not an implemented product. No existing AIEC system, repository, service, or data was inspected or changed. The **student portal** is new scope proposed by this brief; it is not part of the approved 22 P0, 8 P1, or 3 P2 features. See [10 — Student Portal](10-Student-Portal.md) before assigning it to a release.

## Reading paths

- **Design or build the shared interface:** [Foundations and tokens](01-Foundations-and-Tokens.md) → [Components](02-Components-and-Patterns.md) → an experience specification.
- **Review product scope and journeys:** [Experience map](00-Experience-Map.md) → the experience specification → [Screen register](11-Screen-Register.md).
- **Review the visual direction:** open [UrmiNexus-Design-Board.html](UrmiNexus-Design-Board.html). It includes labelled wireframes, responsive comparisons, a token and component sheet, and state samples. It is an offline design artifact, not the application.

## Deliverables

| File | Purpose |
|---|---|
| `00-Experience-Map.md` | Seven surfaces, role and context boundaries, sitemap, cross-experience navigation, and scope reconciliation. |
| `01-Foundations-and-Tokens.md` | Visual direction, CSS tokens, typography, colour, space/grid, breakpoints, motion, responsive and accessibility requirements. |
| `02-Components-and-Patterns.md` | Component anatomy, variants, states, interaction, naming, and common async/validation patterns. |
| `03-Marketing.md` | UrmiNexus public marketing website. |
| `04-Onboarding.md` | Registration, verification, sign-in, recovery, workspace creation, and resumable onboarding. |
| `05-Workspace.md` | Shared staff shell, dashboard, leads, enquiries, follow-up queue, settings, and administration. |
| `06-Website-Builder.md` | Templates, content editing, theming, pages, responsive preview, revisions, publishing, and domains. |
| `07-Public-Websites.md` | Brandable public consultancy sites, host states, enquiry forms, and public errors. |
| `08-Platform-Admin.md` | Platform operator directory, support cases, plans and allocations, and gated operations. |
| `09-Student-Portal.md` | Added, separate student-facing experience and its prerequisites. |
| `10-Student-Portal.md` | Authoritative scope reconciliation and approval gates for the student portal extension. |
| `11-Screen-Register.md` | Screen-by-screen specification and wireframe index with blueprint traceability. |
| `UrmiNexus-Design-Board.html` | Self-contained offline board; no network, account, or runtime required. |
| `UrmiNexus-Design-Tokens.json` | Portable initial token values; the Markdown file is the normative rationale and role table. |

## How to read the specifications

The screen register gives each screen a stable ID, purpose, audience, primary action, regions, and states. Experience documents explain the task flow and detailed layout rules. Wireframes are **illustrative** synthetic content; they do not show verified AIEC claims, actual pricing, completed bookings, real payments, or connected providers.

**P0** is the controlled private pilot, **P1** is required before public launch, and **P2** is post-launch. A mock-up may include a disabled, labelled future state to demonstrate layout, but that is not a claim that it is available. Student portal designs are **P-EXT**, separate from those counts.

### Traceability and change control

- The product blueprint remains the authoritative baseline for existing features and priorities. This package may clarify their screens and components but does not promote them.
- Student portal items in the screen register are `P-EXT` and require a separate product decision, data inventory, capacity plan, acceptance criteria, and privacy review. The portal should not block the first pilot.
- Tenant branding applies to the public website and, optionally in the proposed student portal, to its clearly identified consultancy header. It never replaces the UrmiNexus staff or platform administration shell.
- A wireframe is not a test result. Future implementation must meet the acceptance conditions in the blueprint and validate actual behaviour; no accessibility conformance or security certification is asserted here.
