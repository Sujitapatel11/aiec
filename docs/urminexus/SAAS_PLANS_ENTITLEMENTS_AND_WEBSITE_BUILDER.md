# UrmiNexus SaaS Plans, Entitlements & Website Builder — Engineering Decision

**Status:** Approved product direction; implementation not yet complete  
**Currency / billing assumption:** NPR, monthly recurring plans  
**Scope:** UrmiNexus platform and consultancy tenants. AIEC remains the initial/reference consultancy tenant and keeps its existing CRM workflow and data.

## 1. Product boundaries

- **UrmiNexus platform:** public marketing, authentication/onboarding, tenant provisioning, plan catalogue, subscription lifecycle, entitlement evaluation, template catalogue, publishing orchestration, platform administration.
- **Consultancy tenant:** its own workspace, members, CRM records, website content, domain configuration, enquiries, and subscription state.
- **AIEC:** an ordinary first-class consultancy tenant with its existing data and workflow. Do not fork, clone, or hard-code AIEC-only CRM behaviour into the platform.
- Tenant selection must come from authenticated membership / validated host context. Never accept a client-supplied tenant ID as proof of access.
- Website publishing and CRM permissions are separate capabilities. A Free tenant can publish a website but cannot access CRM APIs.

## 2. Plan catalogue (NPR / month)

| Capability | Free | Starter — NPR 500 | Growth — NPR 750 | Pro — NPR 1,100 |
|---|---:|---:|---:|---:|
| Published website | Yes | Yes | Yes | Yes |
| UrmiNexus subdomain | Yes | Yes | Yes | Yes |
| Custom domain | No | Yes | Yes | Yes |
| Website templates | 1 | All standard | All standard | All standard |
| Branding, pages, contact form | Basic | Full | Full | Full |
| Enquiry capture | Public form only | Yes | Yes | Yes |
| CRM lead pipeline & assignment | No | Yes | Yes | Yes |
| Follow-up reminders, notes, tasks | No | Basic | Advanced | Advanced + automation |
| Staff seats | Owner only | Up to 3 | Up to 10 | Up to 25 |
| Student profiles & lifecycle | No | No | Yes | Yes |
| Applications & offer tracking | No | No | Yes | Yes |
| Universities / courses catalogue | No | No | Yes | Yes |
| Student document workflow | No | No | Yes | Yes |
| Student portal | No | No | Yes | Yes |
| Staff roles & permissions | Owner only | Basic | Standard | Advanced |
| Finance records, invoices, expenses | No | No | No | Yes |
| Revenue / commission reporting | No | No | No | Yes |
| Analytics | Website basics | Lead metrics | Operations | Advanced |
| Workflow automation | No | No | Basic | Advanced |

### Commercial guardrails

- All plans are monthly. No annual discount or billing promise until retention, payment collection and support costs are measured.
- Payment gateway fees, custom-domain registration, premium integrations and any third-party usage charges are not included in plan prices.
- Do not advertise unlimited seats, storage, AI usage, document bandwidth or support at these prices.
- Before enabling uploads, define enforceable per-plan storage and file-size quotas. Do not launch paid document storage without quota enforcement and a cost/abuse policy.
- The Free plan is a website product, not a free CRM trial. Public enquiry capture may be routed to the owner contact inbox or a basic form destination; it must not silently create CRM records for a Free tenant.
- Downgrade/expiry must never delete tenant data. Apply a documented grace period, block new use of gated features, and keep read/export access to existing data during the grace period. Define retention and deletion separately.

## 3. Existing implementation audit (branch reviewed)

The current branch already contains:
- `Consultancy`, `ConsultancyMembership`, `ConsultancyDomain`, and `ConsultancyWebsite` models.
- A public consultancy workspace request endpoint and platform-admin provisioning endpoint.
- Owner/admin tenant website settings, verified-domain workflow, and a public tenant website renderer resolved from the Host header.
- Existing CRM areas including leads, counselling notes, follow-ups, tasks, appointments, student profiles, applications, offers, document workflows and student portal routes.
- A tenant membership resolver that fails closed when tenant selection is ambiguous.

Not yet established by the reviewed code:
- A subscription/plan model and payment lifecycle.
- Server-side plan entitlement checks on every gated API and UI route.
- A complete visual page builder with reusable templates, draft revisions, preview and safe publishing workflow.
- Public owner self-service signup that provisions a usable active workspace after a verified identity/payment/onboarding policy.
- Enforced seat/storage/usage quotas and downgrade/grace-period handling.

Do not infer production readiness from the existence of the tenant and website models alone.

## 4. Target architecture

### Domain model (proposed; do not implement without migrations and tests)

- `Plan`: immutable/versioned plan key, display name, currency, monthly price, active flag.
- `PlanEntitlement`: normalized feature key + typed value (boolean, integer limit, or structured quota). Avoid scattering plan-name conditionals across views.
- `Subscription`: one current subscription per consultancy, plan, status, start/renewal/end timestamps, provider reference; retain history.
- `SubscriptionEvent`: append-only audit of checkout, activation, renewal, payment failure, cancellation, expiry, downgrade and admin override.
- `WebsitePage` / `WebsiteRevision`: tenant-owned page tree and immutable published revision; validate content schema and sanitize user content.
- `Template` / `TemplateVersion`: platform-owned, versioned template definitions; tenants reference versions, not mutable shared template data.
- `UsageCounter` or ledger: enforce seats, storage and any metered limits atomically.

### Enforcement

- Implement a central entitlement service, e.g. `has_entitlement(consultancy, key)` and `get_limit(consultancy, key)`.
- Enforce at the API/service layer, not only by hiding navigation items in React.
- Fail closed if the tenant or subscription cannot be resolved. Do not treat missing subscription data as Pro.
- Apply tenant scope first, then entitlement check, then object-level permission.
- Cache only with subscription/version invalidation. Avoid stale entitlements after downgrade.
- UI uses the server-provided effective entitlement payload only for presentation; backend remains authoritative.
- Add regression tests for cross-tenant access, plan boundary access, expired subscription, ambiguous membership, and downgrade behaviour.

### Website creation flow

1. User signs up and verifies email.
2. Create an isolated consultancy workspace in a pending state; create owner membership and default website atomically.
3. Owner chooses a versioned template.
4. Owner edits pages/sections, logo, colours, services, destinations, universities, courses, testimonials and contact information.
5. Autosave draft with validation and revision history.
6. Preview renders the exact draft revision without exposing it publicly.
7. Publish creates an immutable published revision. Only verified tenant domains or the assigned UrmiNexus subdomain can serve it.
8. Public renderer resolves tenant by trusted hostname, never by query-string tenant ID.
9. CRM navigation/API availability is derived from plan entitlements; Free users see website management and an upgrade explanation only.

## 5. AIEC workflow mapping

Preserve and entitlement-gate existing modules rather than rebuilding them:

- Starter: existing Leads, LeadActivity, FollowUp, Task, Appointment, counselling notes and basic lead reports.
- Growth: existing StudentProfile, Application, ApplicationOffer, ApplicationTimelineEvent, country/course catalogues, document requirements and student portal.
- Pro: finance records/invoice and expense features only after a separate audit confirms the existing finance data model, permissions, reconciliation and reporting are production-safe. Do not claim a finance module exists merely because a generic payment/process model exists.
- Shared foundation: consultancy membership, tenant isolation, staff assignments, audit trail and website publishing.
- Any existing AIEC records remain associated with the AIEC consultancy. No data migration or reassignment is part of plan rollout.

## 6. Payment decision

For Nepal-first rollout, implement a provider adapter boundary and provider-neutral subscription records first. Do not assume Stripe is available or appropriate for Nepal. Khalti can be evaluated as the first subscription checkout provider after merchant onboarding and webhook verification are confirmed. eSewa can follow. Never store card details.

Student/consultancy payments are distinct from UrmiNexus subscription payments. Student funds must settle directly to each consultancy's approved merchant account; UrmiNexus must not pool or hold student funds without explicit provider and legal approval.

## 7. Safe implementation sequence / acceptance gates

1. **Baseline & isolation:** verify current CI, migrations, membership scoping and existing AIEC workflows. Resolve the current long-lived feature branch divergence before merging any accumulated work.
2. **Plan catalogue:** add versioned plan/entitlement models, seed migration, admin/read API and deterministic entitlement service. Test default/missing subscription fail-closed behaviour.
3. **Enforcement:** add entitlement checks to all affected CRM APIs and staff-seat creation; test each plan and cross-tenant boundary. Existing AIEC tenant receives an explicit migration/entitlement decision, not an implicit Pro bypass.
4. **Subscription lifecycle:** add provider-neutral checkout state, signed webhook verification, idempotency, audit events, cancellation, expiry, grace period and downgrade policy. Do not enable live checkout until merchant credentials and sandbox tests exist.
5. **Website builder foundation:** templates/versioning, page schema, draft revisions, preview and publish. Add XSS/content sanitization and host/domain tests.
6. **Owner onboarding:** verified signup, workspace provisioning, owner invitation/reset, choose plan/template, subdomain assignment and onboarding recovery.
7. **UI:** website builder and entitlement-aware CRM navigation. UI hiding is supplementary only.
8. **Release:** CI, migration dry-run, security review, tenant isolation regression suite, frontend production build, preview deployment and manual end-to-end verification.

### Release blockers

- Any failing migration, auth, tenant isolation or security test.
- Any endpoint exposing CRM data to Free or another tenant.
- Publishing an unverified domain or draft content.
- Payment webhook without signature verification and idempotency.
- Downgrade that deletes or silently mutates customer data.
- No reproducible rollback / backup plan for schema changes.

## 8. Current decision

The plan prices and feature boundaries above are the product baseline. This document is an engineering specification only; it does not claim that billing, plan enforcement, the full page builder, or payment collection have been implemented. Proceed in small, reviewable pull requests with CI evidence. Do not merge the existing large UrmiNexus consolidation PR solely to make the feature appear complete.


## 9. Implementation status — 2026-12-17

The current feature branch now includes an initial owner-facing visual builder in `frontend/src/pages/WebsiteBuilder.jsx`:
- Three selectable education-consultancy starter layouts.
- Editable hero, highlight, section content, logo URL, contact details, location and brand colors.
- Add/remove content sections.
- Responsive desktop/mobile preview of current unsaved edits.
- Save-draft action using the existing tenant website API.
- Publish action guarded by a verified primary custom domain.
- Owner dashboard entry and authenticated `/website-builder` route on both platform and tenant hosts.

Backend additions on the branch:
- Self-service workspace signup creates an active owner membership and an unpublished starter website draft.
- Authenticated website settings response includes the consultancy identity.
- Draft preview read endpoint is available.
- Publishing requires a verified primary custom domain.

### Not yet release-ready
- The frontend preview deployment must finish and be manually exercised.
- The backend branch has not been deployed to the existing Render service; the service currently tracks `main`.
- No automated end-to-end test has yet proven signup → login → builder → save → publish on a real tenant.
- A first-party UrmiNexus wildcard subdomain is not yet provisioned. Publishing currently requires a verified custom domain.
- The editor is a structured section editor, not a freeform drag-and-drop page composer.
- Subscription migration and entitlement tests still need execution in a backend runtime.

Do not describe the website builder as production-complete until these checks pass.
