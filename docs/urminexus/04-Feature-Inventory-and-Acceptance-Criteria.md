# UrmiNexus — Feature Inventory and Acceptance Criteria

**Version:** 1.0 · **Baseline date:** 17 December 2026  
**Status:** Proposed priorities and measurable conditions for review

## 1. How to use this inventory

- **P0 — Required for MVP:** required for a controlled private pilot using real or synthetic pilot tenants. Not “nice to have.”
- **P1 — Required before public launch:** required before general availability or a public self-service launch. It may be implemented during the pilot, but is not waived at launch.
- **P2 — Post-launch enhancement:** intentionally outside the initial launch commitment. It still needs acceptance criteria before it is committed to a release.

`L1–L7` map to the seven layers in the PRD: **L1** marketing/platform, **L2** onboarding/workspace, **L3** website builder, **L4** public renderer, **L5** CRM/operations, **L6** tenant administration, **L7** platform administration. Priorities apply to the **deliverable capability**, not to a partial shell. The **acceptance** column states a testable result. The **measurable done** column is the evidence needed to close the requirement. Full step-by-step acceptance descriptions and non-goals are in the PRD. Cross-cutting requirements in PRD §5 and the NFR release gates apply to every feature below.

**Evidence baseline:** no feature below is known to exist in AIEC or any existing UrmiNexus system. This is a proposed inventory. AIEC requirements must be added after discovery and change control; they are not silently assumed already implemented.

## 2. Feature inventory

### L1 — Marketing and SaaS platform

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| MKT-01 | Public value proposition and entry points | P1 | Landing page explains the service and offers sign-up/sign-in; primary calls to action work by keyboard and link to the intended routes. At 360/768/1440 px there is no horizontal overflow; displayed claims and pricing match approved copy. | One link-and-keyboard check across three widths; an approved content review; zero broken primary routes; relevant current plan shown correctly. |
| MKT-02 | Plan, pricing, and policy information | P2 | Public plan and policy routes explain current plans, billing status, terms, privacy, and cancellation. Displayed inclusions and currency match the admin plan record; policy routes return 200 and cancellation route is visible before activation. | Product and policy reviewer approve exact content; one automated link check plus a screen-by-screen comparison with the current catalog passes. |

### L2 — Consultancy onboarding and workspace creation

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| ONB-01 | Account registration, verification, sign-in, and recovery | P0 | Verified identity gates privileged actions. Verification/recovery tokens work once, expire and are rejected after use. Invalid sign-in uses a generic error. Repeated failed attempts are throttled; sign-in grants only assigned memberships. | Positive and negative automated tests for all four flows pass; operator reviews actual email delivery and a manual end-to-end run on staging. |
| ONB-02 | Workspace creation and owner membership | P0 | An authenticated user creates one workspace and an owner membership atomically with a unique slug. Failure leaves no tenant/membership/site. Concurrent slug requests have one winner. Defaults and starter draft exist; tenant A cannot access tenant B. | Transaction, concurrency and cross-tenant negative tests pass; a fresh pilot user completes the flow without help. |
| ONB-03 | Guided, resumable onboarding | P0 | Server-backed checklist shows the next unfinished action, preserves draft progress after interruption, and does not falsely say setup is complete. Dismissal is non-destructive. | At least 4 pilot-user task trials reach first published page; checklist values are verified against persisted state in the test records. |

### L3 — No-code website builder

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| WBL-01 | Template gallery and safe template selection | P0 | Three complete responsive consultancy templates are available with home, services/programmes, about, and working enquiry paths. Applying a template does not overwrite live content. Missing media has a deliberate fallback. | Each template passes draft/preview/published smoke tests at three reference widths; product review confirms completeness and distinctness; registry validates versions. |
| WBL-02 | Logo and favicon upload | P0 | PNG/JPEG/WebP logo and PNG/ICO favicon accepted within 2 MB/512 KB respectively. Invalid, malformed, or oversized files give specific errors. Replacement never mutates published content; no tenant can retrieve another’s private asset. | Valid upload/replace/remove and rejected upload tests pass; cross-tenant asset denial is recorded; published old snapshot still resolves its original asset. |
| WBL-03 | Theme controls | P0 | Brand/text colours, typography, density, button/link style and reset affect declared surfaces. Contrast is checked or clearly flagged in the editor; arbitrary CSS/scripts are not accepted. | Standard palette edit/reset tests visibly affect preview and published snapshot; contrast and invalid-settings cases pass. |
| WBL-04 | Section-based page composition | P0 | Hero, rich text, heading, programme cards, feature list, testimonial, image/text, team, FAQ, call to action and enquiry form can be added, reordered, hidden, configured, or removed. Each instance and type validates; save/reopen preserves order and content. | One complete page uses each initial component at least once; each schema accepts valid input and rejects malformed input without damaging other sections. |
| WBL-05 | Page and navigation management | P0 | Create, rename, duplicate, hide, delete, and reorder pages and navigation; set a home page. Paths are unique and normalised. At least 10 pages can be created on the default tier. Hidden/deleted pages are not public. | Create/order/rename/delete/navigation tests pass in draft; public links match the published snapshot; uniqueness and reserved-path tests pass. |
| WBL-06 | Draft save, preview, history and recovery | P0 | Server-side optimistic saves prevent silent overwrite; unsaved changes survive recoverable errors; at least 20 revisions are restorable as new drafts. Protected preview is unguessable/non-indexable and cannot mutate public output. | Two-tab conflict, interrupted save, reload/reopen, preview access denial and restore tests pass; preview and published components match on the standard fixture. |
| WBL-07 | Publication, rollback and audit | P0 | Publishing a valid draft creates an immutable complete snapshot and updates the public site within 60 seconds in a normal test. Validation failure keeps the old site live; retries do not duplicate; rollback restores an older snapshot and is audited. | New publish, invalid publish, retry, rollback, unpublish and actor/audit checks pass; the public response matches the selected snapshot and its assets. |
| WBL-08 | Unsaved-edit and destructive-action safeguards | P0 | Leaving unsaved work prompts or keeps recoverable input. Delete, unpublish, reset and live overwrite require a clear confirmation naming the consequence; no action relies on colour alone. | Destructive-path and keyboard-only review passes; deliberate cancellation leaves data and publication state unchanged. |

### L4 — Public tenant website renderer

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| PUB-01 | Host-to-tenant rendering and safe public states | P0 | Each mapped hostname returns only its own published snapshot/assets; unknown, unpublished and suspended tenants have neutral states. Cache, host and redirect tests never serve another tenant’s content. | Three-tenant matrix plus unpublished/disabled/unknown-host negative tests pass; no per-tenant deployment or code change is needed. |
| PUB-02 | Responsive, accessible and SEO-ready pages | P0 | Shared templates have semantic structure, keyboard-operable navigation/forms, visible focus and labelled controls. No unintended horizontal scroll at 360/768/1440 px. Metadata, canonical URLs, sitemap/robots and 404 behave per host. | Zero critical/serious findings in the supported-template automated WCAG 2.2 AA audit plus documented manual keyboard/contrast review; one metadata/robots/canonical/404 test passes per template. |
| PUB-03 | Secure public enquiry submission | P0 | Valid submission is durably stored under the host-resolved tenant with source and appears in its inbox. Invalid input is explained, disabled forms are not writable, rapid retries are bounded, and spoofed tenant fields cannot redirect data. | Valid/invalid/inactive/rate-limit/retry/spoof/cross-tenant tests pass; a website submission appears in the correct CRM record and nowhere else. |
| PUB-04 | Indexing controls, redirects and branded errors | P1 | Preview/unpublished/private routes are noindex and absent from the sitemap. Public indexing can be enabled explicitly. Redirects stay same-site and preserve only allowed parameters. Unknown routes return branded 404s. | Robots/sitemap/header/redirect/404 matrix passes on a published hostname; unsafe destinations and cross-host redirect attempts are rejected. |
| PUB-05 | Verified custom domain connection | P1 | Owner enters a hostname and sees pending DNS, certificate, active and action-needed states. No unverified, duplicate-claimed, or pending-certificate hostname is active. HTTPS serves the same published site after both checks pass. | A real project-controlled test domain completes the documented DNS flow over HTTPS; mapping/removal/duplicate-claim tests pass; entitlement and provider constraints are explicit. |

### L5 — Consultancy CRM and operations

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| CRM-01 | Leads list, search, filter and detail | P0 | List shows name/contact/stage/owner/next follow-up/last activity. Search, filter by stage/owner and paginate. Detail includes source, next action, related enquiry/notes and timeline; role/assignment scope is enforced. | A counsellor finds a known lead by name and filters by stage/owner in under 10 seconds in a timed test; empty/error states work; cross-tenant denial passes. |
| CRM-02 | Manual lead create/edit and safe duplicate review | P0 | Create/edit with required name, reachable contact, stage, owner and source. A matching contact within the tenant offers open/merge/keep distinct; never silently merges. Edits and ownership changes are attributable. | Create, edit, duplicate, distinct-contact and concurrent-edit tests pass; same email in two tenants remains isolated; required-field and audit checks pass. |
| CRM-03 | Enquiry inbox and idempotent conversion | P0 | Correct tenant’s enquiries appear with read/assign state. Conversion links the original enquiry to one lead; repeat clicks do not duplicate it; original message/source stay intact. | Website-to-lead-to-follow-up E2E passes; concurrent conversion, unauthorised assignment and cross-tenant retrieval tests pass. |
| CRM-04 | Follow-up queue and activity timeline | P0 | Set owner/due time/note; complete, reschedule or cancel with recorded history. Queue shows due/overdue using text labels, within permitted scope. Detail and queue agree. | Create, complete, reschedule, cancel, overdue and cross-tenant tests pass; follow-up appears at the chosen time and completion records actor/time. |
| CRM-05 | Notes, tasks and simple consultation scheduling | P1 | Internal notes and tasks can be recorded. Appointments store UTC plus display timezone, assigned counsellor and status; an overlap is flagged or blocked according to the approved rule; cancel/reschedule retains history. | Create, overlap, reschedule, cancel and timezone-boundary tests pass; no appointment is labelled “invite sent” without a successful send. |
| CRM-06 | Pipeline configuration and explicit outcomes | P1 | Admin edits stage labels/order and configured loss reasons for their tenant only. Terminal outcomes capture required reason/actor; historical stage references remain resolvable. | Rename/reorder/outcome tests pass; another tenant’s pipeline is unchanged; old record filters and history still work; conversion has no unintended billing/permission effect. |
| CRM-07 | CSV import and export | P1 | Template and column mapping, preview, row errors, duplicate handling and explicit confirmation. Imports record batch reference and retries do not blindly duplicate. Export is bounded, tenant-scoped and spreadsheet-injection safe. | 25-row template plus valid/partial-error/re-import files yield accurate counts and audit entries; unauthorised export and direct public-file retrieval fail; hostile cell tests pass. |

### L6 — Tenant administration, users and permissions

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| TEN-01 | Tenant settings, branding and workspace switcher | P0 | Edit tenant display settings/timezone and subdomain safely; switch among verified memberships with visible current scope. Invalid/unavailable subdomains do not partially rename or steal a hostname. | Settings/subdomain collision tests pass; switching tenants changes scope for subsequent requests and no unrelated membership is granted. |
| TEN-02 | Member invitations, roles and ownership transfer | P0 | Owner/admin invite, assign role, revoke invitation, deactivate/remove member. Owner-only actions cannot be performed by admin. Last owner protected; ownership transfer explicit; revoked access rejected for new requests. | Full role/capability matrix, invitation replay, cross-tenant role escalation and last-owner tests pass; audit entries exist for role/invite/removal. |
| TEN-03 | Tenant audit views | P1 | Record actor/service, tenant, action, object, time and result for sensitive changes; redact secrets/contact payloads. Tenant admins see own tenant only; product API cannot alter audit rows. | Event-coverage matrix passes for role change, publish/rollback, export, settings and sensitive record operations; cross-tenant and redaction tests pass. |
| TEN-04 | Plan entitlement view, export and closure | P1 | Owner sees authoritative plan/limits/expiry. Limit message names exact constraint; export is scoped and authorised; closure confirmation follows an approved retention schedule. | Expiry/limit/grace/export/closure drills pass; blocked operations preserve existing data; only authorised members can retrieve an export. |

### L7 — Platform administration and subscription management

| ID | Feature | Priority | Acceptance criteria | Measurable done |
|---|---|---|---|---|
| PLT-01 | Tenant directory, status and controlled support | P0 | Authorised platform operators find tenants, view metadata/status/entitlement/quota summaries, suspend or reactivate with reason, and manage a support case. Default list excludes lead contacts and enquiry bodies. | Only platform roles access the surface; suspend/reactivate and cross-role tests pass; every transition has operator, reason, time and before/after state. |
| PLT-02 | Plan catalog, allocation and lifecycle | P0 | Define plans/limits; assign trial/pilot allocation and end date; activate/cancel/expire using explicit state transitions. Tenant sees only entitlements. Offline settlement is clearly recorded as offline; no fabricated online payment. | Catalog edit, allocation, expiry/grace, cancel and re-subscribe drill pass with audit; no direct database edits; stale/duplicate actions cannot silently reactivate a cancelled subscription. |
| PLT-03 | Approved online subscription provider | P2 | Only with an approved provider: signed webhook verification, duplicate/out-of-order handling, idempotent authoritative state, refund/cancellation policy and reconciliation. | Valid/invalid signature, duplicate/reordered/early webhook tests and sandbox checkout/reconciliation (if available) pass; real activation awaits approved production credentials and provider terms. |
| PLT-04 | Platform capacity and operations dashboard | P2 | Show measured provider usage, configured thresholds, errors, pending support and expiry states with freshness timestamp. Distinguish actual usage from estimates and exclude unnecessary contact data. | A simulated 80%/95% quota drill triggers the intended notices; operator can identify resource, tenant and date; alerts and threshold records are inspected in a review. |

## 3. Priority summary and exclusion list

| Priority | Feature count | Definition of coverage | Typical features |
|---|---:|---|---|
| P0 | 22 | Required for a controlled MVP pilot; not optional and not a claim of public launch readiness. | Identity, tenancy, draft/publish builder, platform-host renderer and enquiry form, enquiry-to-lead follow-up, member roles, internal plan allocation. |
| P1 | 8 | Required for a public launch or general availability. | Marketing entry/policy pages, indexing/redirects/custom domains, scheduling/pipeline config, CSV, audit views, export/closure. |
| P2 | 3 | Post-launch, separately scoped. | Provider-backed subscription checkout, platform capacity dashboard, and other explicitly labelled extensions below. |

**Explicitly not in these counts or MVP:** course catalogue or application-case management, university admission portal, visa document processing, automated commission or accounting, external calendar sync, automated email reminders, custom role builder, multi-language content authoring, file uploads on public forms, real-time co-editing, mobile apps, white-label resale, and a full analytics warehouse. Add any of these as a new scoped feature after discovery rather than assuming the MVP already covers them.

## 4. Release traceability

Every release candidate should list implemented feature IDs, the date and environment of its test evidence, who reviewed the acceptance tests, the outstanding defects, the current free-tier headroom, and the risk owner for anything unresolved. P0 closure does not imply P1 is complete. “Pilot” remains private/controlled until public-launch evidence is complete. No feature in this baseline has been tested or deployed; these criteria are the plan for later verification.
