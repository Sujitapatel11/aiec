# UrmiNexus — System Architecture

**Version:** 1.0 · **Baseline date:** 17 December 2026  
**Status:** Proposed target architecture; no code, deployment, or integration has been performed.

## 1. Architectural direction and deployment model

One shared SaaS application, one shared PostgreSQL database, explicit tenant scoping at every access boundary, reusable template/component definitions, and one platform deployment serve many consultancies. No tenant gets a code fork, custom database, or unique deployment. A tenant can have its own branding, public hostname, content, staff, leads, and plan entitlements inside that shared platform.

This is a **logical design**. There is no implementation claim. The default product surface is a responsive web application for staff, a public renderer for visitors, and a platform admin area. No mobile or desktop application is required in the MVP. The runtime and language choices below are suggested to reduce integration work, not mandatory branding.

### Proposed default stack

| Area | Proposed choice | Why | Approval or change trigger |
|---|---|---|---|
| Staff app and platform UI | Next.js App Router with TypeScript and a mature React UI foundation | One web codebase, shared layouts and server-side protected operations; server rendering helps initial page load. | If the team cannot operate its runtime securely within free limits, change the frontend runtime rather than the tenancy model. |
| Backend boundary | Next.js server route handlers/actions or a small separately deployed API, with a shared application service layer | Validates identity, tenant membership, permissions, inputs, and transactions; never trusts the browser’s tenant. | Keep deployment within one chosen free-tier runtime where possible; a second runtime can double operational constraints. |
| Database and authentication | Supabase managed PostgreSQL with Auth, Storage considered within the same free project; database RLS as defence in depth | Integrated sign-in, database, and file controls reduce the number of accounts and integrations. | Neon is the principal fallback if Supabase free limits or eligibility do not fit. With Neon, an auth/storage decision must be made and approved separately. Do not operate both as production stores. |
| Public rendering | Same server-side renderer for subdomains, with static/edge caching where safe | Exact shared templates and predictable host-to-tenant routing; a per-tenant deployment is unnecessary. | Confirm wildcard DNS, cache invalidation, and Worker/request accounting with the selected hosting account before launch. |
| Assets | R2 or Supabase Storage only after verifying free eligibility and public access/caching behaviour | Object storage suits images and is cheaper than serving large binaries through app routes. | If no approved no-cost store fits, do not promise public asset upload in production. |
| Background work | Database-driven work records handled by a scheduled, idempotent worker inside the selected free runtime, within a bounded batch | Publication cleanup, reminders, usage checks, and expiry checks need a retryable path without an always-on server. | The provider’s cron/trigger quota and timeout are verified. No assumed paid queue or paid long-running jobs. |
| Public email | Approved no-cost transactional sender or Supabase email hook where eligible | Shared signup/invite/recovery and future reminders need deliverability, rate control, and a clear sender. | If free eligibility is not established, block self-serve public onboarding; never use an unapproved fallback. |

Do not assume a current React starter, design system, or server framework is already selected in an existing codebase. The choices above are new-product recommendations. Use a minimal dependency surface and lockfile/version pinning when implementation starts.

## 2. System context

```text
  Prospective student / guardian         Consultancy staff                UrmiNexus operators
             |                                  |                               |
             | HTTPS (platform/custom host)     | HTTPS (staff workspace)       | HTTPS (platform admin)
             v                                  v                               v
  +---------------------------------------------------------------------------------------------+
  |                         Shared UrmiNexus application / HTTPS boundary                       |
  |  Public host resolver -> renderer -> enquiry form     Staff workspace -> CRM / site builder |
  |  Protected tenant APIs: session -> tenant membership -> capability -> validated operation   |
  |  Separate platform-admin API: platform role -> audited support action                       |
  |  One template registry and shared domain/service layer                                      |
  +----------------------------+----------------------------+----------------------------------+
                               |                            |
                               v                            v
                   +-------------------------+      +-----------------------------+
                   | Shared PostgreSQL       |      | Private-by-default assets   |
                   | identity + memberships  |      | logo, favicon, site media   |
                   | tenant-scoped data      |      | immutable versioned objects |
                   | RLS and app checks      |      +-----------------------------+
                   +-------------------------+                    |
                     |                    |                       v
                     v                    v           Public snapshot/asset access
               Scheduled work      Auth/mail provider    through scoped delivery
               / idempotent jobs   for identity/sends
```

External providers supply identity, email, compute, data storage, and DNS/TLS. Those are business-critical external dependencies, not UrmiNexus-owned components. A tenant custom domain is an external DNS change by the consultancy; the platform verifies rather than controls the customer’s registrar. The public page does not call the staff API with a user’s privileges.

### Request paths

1. **Public page view:** resolve hostname → find an active, mapped tenant and published snapshot → render only that immutable content → cache only when the cache key includes hostname and a version/digest. An unknown hostname, unpublished site, or suspended tenant uses a safe non-disclosing response. The cache never stores an authenticated draft preview under a public URL.
2. **Enquiry submission:** public form context identifies the site/form → server resolves the tenant from the context and authoritative site record → validates form state, data, and abuse controls → writes an enquiry only within the resolved tenant → confirms only after the commit. The browser cannot choose another tenant by changing a field.
3. **Staff workspace operation:** authenticate session → check user membership and tenant status → check the required action capability and record assignment if any → execute through a tenant-scoped service/repository → return only fields allowed by the role → write a safe audit event where sensitive. Every request is re-authorised, even after the page loads.
4. **Platform operation:** authenticate a platform operator → verify a distinct platform capability → act on metadata or a narrow approved support action → record reason and before/after state. This route is not a tenant staff session with a magic role.
5. **Background work:** claim a due work record with a lease or conditional state transition → re-establish tenant scope from the record, not an untrusted job payload → perform one idempotent step → record result/retry time. A second worker cannot publish or deliver the same job twice without an idempotency guard.

## 3. Tenancy, data isolation, and authorization

### Isolation model

Tenant isolation is a **shared-schema** design, not “filter by a URL parameter.” Each tenant-owned table has a non-null tenant identifier; every read, write, and unique business constraint is scoped to that tenant. There is a difference between a global identity (a user can belong to multiple tenants) and tenant-owned data. Platform plan catalogs and the template registry are platform-owned; a template instance in a tenant’s draft is tenant-owned. Global references such as a template identifier cannot be changed by a tenant.

Recommended layers, all checked rather than treated as substitutes:

- **Session and tenant resolution.** Resolve the authenticated identity from a secure server-side session. Accept an explicit selected membership, validate that the membership belongs to the user, and bind subsequent operations to that tenant. Do not let `?tenant=...`, a hidden form field, or an `x-tenant` header independently establish authority.
- **Capability gate.** The shared authorization policy takes a verified actor, selected tenant membership, action, and affected record. It returns allow/deny with the scope. The role is not a single mutable string copied into a token that remains trusted for its lifetime. Re-check changes from the authoritative membership record.
- **Service/repository boundary.** Every tenant-owned query/mutation is issued through a tenant-scoped data-access interface that requires the resolved tenant ID. Avoid global convenience queries that silently forget the scope. Use transactions for multi-record operations and check foreign relationships to prevent cross-tenant references.
- **Database protection.** PostgreSQL RLS and carefully scoped database roles are defence in depth where the selected database supports them. For example, membership can validate an authenticated user’s allowed tenant IDs. The application server must not routinely use an all-powerful database credential for ordinary customer requests. A server connection pooling or privileged service account must be explicitly justified, restricted to the operation, and tested against the same tenant boundary. RLS policies are reviewed with the schema; an application bug or bypass must not become a default cross-tenant read.
- **Object storage boundary.** Tenant IDs in object metadata or object key prefixes are not access control by themselves. Use private buckets for uploads/drafts and controlled signed delivery or a verified gateway for public snapshot assets. Validate object ownership on replacement/removal. A public object URL must be an immutable asset version, not an authorisation to read arbitrary private objects.
- **Output and audit.** Responses use per-role field selection. Audit events capture identifiers, action, result, and actor without copying sensitive payloads. The customer cannot write arbitrary audit content, and an operator cannot use support access as a reason to read private leads without a documented, approved case.

**Security test meaning:** For every P0 data route, the test matrix uses tenant A owner, tenant A staff with limited role, tenant B owner, a user with no membership, a revoked membership, and a request carrying the wrong direct record ID. Public read routes are tested with unpublished and cross-host content. A passing test is evidence of the current implemented release, not a claim that security can never fail.

### Authorization capability proposal

| Capability | Owner | Admin | Manager | Counsellor | Viewer |
|---|---:|---:|---:|---:|---:|
| Tenant settings and plan view | Yes | Yes, non-ownership settings | Read only | No | Read only |
| Change website content and publish | Yes | Yes | Optional explicit grant | Optional content edit, not publish by default | No |
| View tenant-wide leads and manage all records | Yes | Yes | Yes | No; own/assigned only | Read according to approved scope |
| Invite/change members | Yes | Yes | No | No | No |
| Transfer ownership / close tenant | Yes | No | No | No | No |
| View tenant audit records | Yes | Yes | No by default | No | No |

This is a proposed baseline, not an existing consultancy policy. If the user grants Manager or Counsellor additional capabilities, document the grant and test it. Custom roles or field-level restrictions are `P2`. Platform administration is a distinct capability and must never be implied by a tenant role.

## 4. Logical data model

The following names describe entities and relationships; they are not a final SQL schema or migration plan. Every tenant-owned row is tenant-scoped; reference records have explicit ownership. IDs should be opaque and not reveal sequence volume or allow guessing other tenant identifiers. Business constraints must be scoped accordingly.

| Group | Core entities and relationships | Key integrity rules |
|---|---|---|
| Identity and tenancy | **User**, **Tenant**, **Membership**, **Invitation**, **Role/capability policy**; **TenantSettings** and plan **Entitlement** projection | User and membership are separate. Membership is unique per tenant/user and includes role and status. Invitation acceptance is single-use and time-bounded. Ownership is explicit and transfer is audited. Tenant status is separate from billing status. |
| Websites | **Template** (platform), **Site** (tenant), **Draft** (current), **Revision** (immutable draft history), **PublishedSnapshot** (immutable), **Page**, **Section**, **Asset**, **HostnameMapping**, **Redirect** | A site belongs to one tenant. A published snapshot references a validated revision and immutable content/assets. The current live pointer is controlled; a draft pointer does not equal a published pointer. Hostname mapping belongs to one active site. Page paths are unique per site. |
| Enquiries and CRM | **Lead**, **Enquiry**, **LeadEnquiryLink**, **Contact identity fields**, **FollowUp**, **Activity/Timeline**, **Note**, **Appointment**, **PipelineStage/Outcome** | Enquiry arrives with source; conversion is explicit and idempotent. Follow-up owner and due time remain attributable. Leads in different tenants may share a contact email without being merged. A lost stage requires a configured reason. |
| Platform | **Plan**, **PlanEntitlement**, **Subscription/Allocation**, **SubscriptionEvent**, **SupportCase**, **OperatorRole**, **AuditEvent**, **UsageCounter**, **BackgroundJob** | Plan definitions are platform-owned; tenant entitlement changes are audited. Provider webhook events, if later enabled, are uniquely identified and idempotently processed. Usage is accounted by scope and period without disclosing contact data. |
| Security/operations | **Session** (provider-managed or app-bound), **VerificationToken/recovery control**, **IdempotencyKey**, **JobLease**, **Incident/Release record** (where implemented) | Secret values are not placed in logs or audit metadata. Token reuse, job duplication, and event replay must be bounded. |

### Website snapshot contract

A draft or published snapshot contains a **schema version**, tenant/site ID, page list with stable IDs, ordered section instances, typed settings, theme tokens, asset references, and publication metadata. The section registry defines allowed types, variants, input schema, and rendering version. The renderer consumes an allowlisted snapshot, not arbitrary HTML or JavaScript. Sanitised rich text is a constrained value, not a code execution surface.

Publishing performs: authenticate and authorise → validate and normalise the draft against the registry and limits → materialise a complete immutable snapshot plus stable asset references → atomically switch the site’s live pointer to that snapshot → update the cache/version and emit an audit event. A failed validation does not switch the pointer. A rollback points at an older validated snapshot without modifying the draft. Invalidation retries are safe; a stale cache must not hide an explicit unpublish or a tenant status change beyond a documented and tested propagation target.

### Data lifecycle

Draft history and published snapshots are retained within the published plan limits. Assets referenced by an older live or rollbackable snapshot cannot be deleted by a replacement. Unreferenced drafts may be cleaned up by a reviewed policy. CRM records remain available through the plan’s grace/read-only period for export. Suspension is not deletion. Closure and retention follow approved legal/product rules; do not invent automatic hard-delete timing before those rules exist.

## 5. Public rendering, uploads, and safe forms

### Host and cache contract

The canonical tenant identity is resolved from the request host plus a server-verified mapping, not from a path that visitors can edit. Platform subdomains share a clear naming pattern and reserved-label list. A custom hostname enters the mapping only after its verification and certificate state are both active. Tenant suspension and unpublish are authoritative server state and must bypass or invalidate public caches.

Cache keys include the resolved hostname and snapshot/content version; an asset key includes its immutable version/digest. Authenticated preview uses a protected route or unguessable short-lived capability and returns `noindex`; no shared public cache. Avoid caching error responses from another tenant. Query parameters do not alter tenant ownership. Redirects are normalised to same-site paths and checked to prevent open redirects.

### Asset upload and delivery

The upload endpoint validates session, tenant, capability, declared size, actual byte size, decoded image, and type before storing. Use content inspection in addition to MIME headers or file extensions. Generate a new immutable object key; do not accept arbitrary storage paths. Strip or normalise unnecessary metadata if the image pipeline supports it; SVG uploads are excluded initially to avoid script-bearing vector content. Store the original upload privately until publication; publish only assets used in the live snapshot via a controlled delivery path. Never expose raw storage credentials. Removing/replacing an object must not break a live or rollbackable version.

### Enquiry form threat model

The public form has a server-generated site/form context, but the server still checks that it belongs to an enabled form in a published tenant site. Validate allowed fields, lengths, email/phone format where applicable, required consent, and payload size. Avoid blind HTML in user-supplied message rendering. Apply layered rate limits (host/form and connection-derived signals) without relying on a spoofable client IP header. Use a request idempotency mechanism where possible to reduce duplicate submissions; keep failed submissions retryable without buffering unlimited data. The MVP does not accept attachments or execute custom field scripts. A captcha/turnstile-style service is not assumed to be free or enabled by default.

## 6. Integrations, background jobs, and observability

### Provider integration rules

All provider credentials are server-side environment secrets, separated between development, staging, and production. The browser gets only a public key or session scoped to the user. SDKs are wrapped behind interfaces for identity/session, asset store, mail sender, and provider plan adapter; do not let a vendor-specific billing or auth object become the tenant model. Use provider-native security features where available, but the application keeps its own verified membership, entitlement, and audit records.

For an eventual approved payment provider, a raw request body must be verified with the provider’s current signing scheme before parsing; store a unique provider event ID; make the handler idempotent; compare expected tenant/plan references; and derive the new subscription state from the authoritative event sequence. This is `P2`; no such endpoint or provider account is assumed now.

### Scheduled work and failures

The first work queue is a small set of retryable database jobs, not an assumed paid worker cluster. Examples: retry a failed provider mail handoff, reconcile expired allocation state, clear a stale cache entry, expire an unused invitation, or calculate a usage alert. Each job has a unique key or dedupe mechanism, bounded retries with backoff, a last error category, and a dead-letter/inspection state for a human. External sends require idempotency where supported; if not supported, retries are explicitly at-least-once and deduplicated at the application boundary. Use short, bounded batches within provider invocation limits. No long-running document conversion or nightly cross-tenant analytical scan is in MVP.

### Telemetry and budget protection

Capture request/event IDs, outcome codes, latency, service, tenant ID where necessary for diagnosis, and safe error categories. Do not log passwords, access tokens, enquiry message bodies, full contact records, or raw provider payloads. The free plan may retain logs for only a short period; the operator’s monthly budget review is a required compensating procedure. Monitor usage by resource and tenant scope, with an alert and action at the approved thresholds. Prefer a deterministic account-level cost cap where available; a dashboard warning alone does not prevent charges. Where a provider cannot enforce a hard zero-cost limit, the pilot guardrails and operator procedure are a launch gate, not proof of no risk.

## 7. Delivery, backup, and recovery baseline

- **Environments:** a development setup, a staging setup isolated from production data, and a production setup. Only the selected free-tier accounts are provisioned after approval; staging should not double paid or scarce limits unnecessarily. Synthetic data is used in staging. If a truly separate free project is not feasible, preview/test isolation must be documented; never use production credentials or real enquiries for developer testing.
- **Schema and releases:** versioned migrations, a reviewed rollback or compensating plan for breaking changes, and a release identifier. Website schema versions let old snapshots keep rendering while new drafts use a new component version. Do not rewrite live snapshots as part of routine application deployment.
- **Backups:** the free plan may not include a production SLA or automated backup. A regular, owner-run encrypted logical export of the shared database plus an inventory/export of asset objects is a baseline continuity measure. Keep it outside the primary provider in approved storage with restricted access. Before relying on this, check the storage account’s budget and access model; do not assume a new cloud account or storage destination is free.
- **Restore:** document the order (tenant/identity tables, website snapshots, CRM records, storage assets), validation, and tenant-scoped recovery. Rehearse a known restore on staging at least once before the pilot and after a major schema change. A restore must not silently overwrite unrelated tenants or reactivate suspended access. Recovery point and time are governed by the manual schedule and free limits; no RPO/RTO SLA is promised.
- **Incident paths:** handle cross-tenant exposure first (contain, preserve evidence, assess affected tenants, notify as required); then tenant isolation, publish/cache mismatch, email unavailable, DB paused/capped, and assets inaccessible. No production “fix” by directly editing records without a recorded reason and verified recovery path.

## 8. Architecture decision records to confirm before code

| Decision | Default now | Acceptance before implementation |
|---|---|---|
| ADR-01 Shared schema vs per-tenant database | Shared schema; tenant ID on every owned row; capability gate and scoped data access; DB RLS where supported. | Threat model, tenant tests, schema constraints, and a review by an engineer outside the author’s implementation. |
| ADR-02 Application/deployment runtime | One shared Next.js web application and server layer in one selected free runtime; avoid an unnecessary second service. | Verify provider’s runtime limits, server-side operation compatibility, scheduled trigger availability, and deployment credentials. |
| ADR-03 Database/auth/assets provider | Supabase managed Postgres/Auth, conditional Storage; Neon fallback. | Confirm account eligibility without paid activation and free quotas at the time of provisioning. |
| ADR-04 Renderer and snapshot contract | Shared typed section registry and immutable published snapshots; draft/preview are separate. | Versioned template fixtures, supported sections, cache invalidation, and rollback drill. |
| ADR-05 Email and custom domains | No-cost verified sender; platform subdomain first; custom domain only after commercial gate. | Verify sender, free quota, sender domain, DNS/TLS readiness, and no required paid activation. |
| ADR-06 Subscription implementation | Internal plan allocation + manual activation; provider adapter only later. | Entitlement state machine, operator audit, expiry/grace drill, and approved provider terms if applicable. |

**Review sign-off:** Architecture is ready for an implementation kickoff only when the applicable ADRs, vendor eligibility, data rules, and security test plan are approved. This document makes no statement that any provider account exists or is configured.
