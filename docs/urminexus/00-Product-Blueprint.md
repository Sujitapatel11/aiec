# UrmiNexus — Product Blueprint

**Version 1.0 · 17 December 2026 · Proposed for review**

UrmiNexus is a multi-tenant SaaS platform for education consultancies: a no-code website builder and public site, plus a consultancy CRM and operations system, tenant administration, and platform administration. One shared application and shared database serve all consultancies with strict tenant isolation.

**Access and evidence boundary:** this package is a new design baseline. It does not claim access to, inspection of, changes to, tests of, or deployments in GitHub, Vercel, Render, a production database, private repositories, or existing AIEC source code. AIEC is the planned reference consultancy, not an assumed existing feature set.

## Document map

1. [Product Requirements Document](01-Product-Requirements-Document.md) — vision, product layers, user experience, scope, non-functional requirements, assumptions and traceability.
2. [Personas and User Journeys](02-Personas-and-User-Journeys.md) — five planning personas, nine normal/exception journeys, discovery prompts.
3. [Feature Inventory and Acceptance Criteria](04-Feature-Inventory-and-Acceptance-Criteria.md) — 33 features classified as MVP, pre-public-launch, or post-launch, each with acceptance criteria and a measurable completion condition.
4. [System Architecture](05-System-Architecture.md) — proposed shared application/database, authorization and data isolation, publication model, safe assets/forms, operations, recovery and ADRs.
5. [Module Dependency Map](06-Module-Dependency-Map.md) — module boundaries, hard vs runtime dependencies, feature-to-phase mapping and critical path.
6. [Risk Register](07-Risk-Register.md) — 16 scored risks, mitigation, owners, triggers and re-scoring.
7. [Execution Roadmap](08-Execution-Roadmap.md) — 12 gated phases, milestones, and first actions.
8. [Free-Tier and Cost Constraints](Free-Tier-and-Cost-Constraints.md) — vendor constraints checked 17 December 2026, zero-budget gates, pilot guardrails, and limitations.

## Baseline at a glance

| Decision | Proposed baseline |
|---|---|
| MVP pilot | **22 P0 features** covering secure onboarding, a complete draft-to-publish builder, platform-subdomain sites, secure enquiry intake, lead-to-follow-up CRM, roles, and manual plan allocation. |
| Before public launch | **8 P1 features**, including public marketing/policy information, metadata/redirects/custom domains, scheduling, pipeline configuration, CSV import/export, audit views, and export/closure. |
| Post-launch | **3 P2 features**, including approved online subscription checkout and a capacity dashboard. These are not part of the launch promise. |
| Architecture | Shared schema with explicit tenant scoping, server-side capability checks, database controls as defence in depth, reusable versioned website sections, and immutable published snapshots. |
| Budget | No paid subscription, domain purchase, paid API, or automatic overage assumed. Free-tier eligibility, auth email, database capacity, backup, and custom-domain activation are explicit gates. |
| Pilot boundary | Controlled tenants only. The roadmap does not equate a working page with public-launch readiness. |

## Key constraints to review first

- **Custom domains are not assumed to be free.** Cloudflare’s public plan table lists a hostname allowance, but its enablement documentation asks non-enterprise users for payment information. Platform subdomains are the baseline; custom domains are gated P1.
- **Authentication email is a launch-critical dependency.** The reviewed Supabase documentation confirms a very small built-in hourly email allowance. Confirm an approved no-cost sender before inviting external staff or opening public signup.
- **Zero-cost needs guardrails.** Free resources may pause or hit daily/monthly limits. This plan uses a capped pilot, alerts, bounded operations, and a documented restore process, not an unlimited free-tier promise.
- **AIEC discovery must be evidence-based.** The existing operating model, required fields, role rules, retention policy, and commercial choices need owner review before those decisions are frozen.

This blueprint contains no implementation code and no deployment instructions executed against a live system. The companion HTML makes the package readable and searchable offline; the Markdown documents remain the source text.
