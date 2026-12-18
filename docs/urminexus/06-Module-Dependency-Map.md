# UrmiNexus — Module Dependency Map

**Version:** 1.0 · **Baseline date:** 17 December 2026  
**Meaning:** A planning map of capabilities and allowed dependencies. It does not describe existing code or prescribe a folder structure.

## 1. Dependency rules

1. **Direction matters.** A higher layer may depend on a lower shared foundation, but shared foundations do not import product UI or tenant feature modules. For example, the renderer uses a validated website snapshot and a safe component registry, not the editor’s privileged client. A tenant CRM module does not decide another tenant’s plan.
2. **Two distinct dependencies.** A **hard prerequisite** means a phase should not pass its exit gate without the dependency. A **runtime integration** is an interaction between capabilities after their contracts are defined. Features can be developed in parallel behind contracts, but no phase claims a tested end-to-end workflow before its required integration exists.
3. **Foundation is not a feature.** Identity, tenancy, policy, audit, schema validation, asset handling, and test fixtures are shared contracts. Every relevant feature consumes them; duplicating a tenant filter or editor validation in a separate module is a design smell.
4. **No cyclic business ownership.** For example, billing defines entitlements; website/CRM read entitlements and do not write subscription state. CRM does not create or authenticate staff. Tenant administration owns membership changes; identity owns authentication. A module can call a policy service without owning its tables.
5. **Draft, publication, and current state are separate.** The builder produces a validated revision; the publisher creates a snapshot and switches the live pointer; the renderer only reads a permitted snapshot. A live website cannot be mutated by opening the editor.
6. **Platform scope is not tenant scope.** Platform admin may inspect metadata or take approved support actions through explicit platform APIs. It does not gain implicit tenant CRM permission. Tenant capability checks are not reused for platform admins without a separate policy path.

## 2. Module boundaries and contract ownership

| Code | Module | Owns | Hard prerequisites | Direct consumers |
|---|---|---|---|---|
| F0 | Shared UI and accessible interaction patterns | Loading/empty/error states, form/control primitives, responsive layout conventions | Design tokens and app shell | All authenticated modules, public form components |
| F1 | Identity and session boundary | Authentication integration, secure sessions, signup/login/recovery, account-level security controls | Approved auth provider and rate controls | Onboarding, invitations, workspace shell, platform admin |
| F2 | Tenant directory, membership, and policy | Tenant lifecycle metadata, memberships, role/capability policy, invitation state, tenant selection, status gate | F1, data-integrity rules | Every tenant-owned module, support and plan views |
| F3 | Data-access boundary and migration conventions | Shared database access, tenant-scoped repository pattern, constraints, optional RLS, schema versions | Approved database; F2 identity/membership identifiers | Website, CRM, usage and platform records via explicit APIs |
| F4 | Asset gateway | Upload validation, private storage, immutable versions, controlled public delivery, quotas | F2, F3, approved asset store | Builder, publisher, renderer |
| F5 | Safe content and component registry | Allowed schema and rich-text rules, section/template registry, render primitives and variants | F0, typed schemas and versioning | Builder, preview, publisher, renderer |
| F6 | Audit and safe operations | Redacted audit events, request correlation, job/retry state, usage observations | F2, F3; platform-only event scope | Member changes, publishing, CRM sensitive actions, platform actions |
| F7 | Plan entitlement and allocation state | Plan catalog, per-tenant entitlements, lifecycle transitions, limit checks, audit hooks | F2, F3, F6 | Onboarding, builder/storage/CRM limit gates, tenant plan view, platform admin |
| MKT | Marketing and entry points | Approved public platform pages, links, signup and policy routes | F0, F1, F7 catalog read | Prospective owners |
| ONB | Onboarding and workspace creation | Signup journey, workspace creation transaction, starter draft, server-backed checklist | F1, F2, F3, F7, starter site and initial settings | Staff shell |
| WBL | Website builder | Gallery, theme, pages/sections, draft/revisions, preview, publish/rollback, hostname controls | F2, F4, F5, F6, F7; F3; publication service contract | Owner/admin editors, public publication |
| PUB | Public renderer and enquiry capture | Host resolution, public page/asset renderer, enquiry form and confirmation, redirects, metadata | F5, F6, F7, public snapshot service; approved host/DNS and email policy | Public visitor, CRM inbox through enquiry intake contract |
| CRM | Lead, enquiry, and follow-up operations | Leads, enquiries and links, assignments, follow-up queue, timeline, notes, pipeline, CSV and scheduling | F2, F3, F6, F7; PUB enquiry intake contract; F0 | Counsellor/manager/admin workflows, future notification hooks |
| TEN | Tenant administration | Settings, workspace switcher, member management UI, tenant audit/plan view, export/closure UX | F1, F2, F6, F7; export domain service | Tenant owner/admin; staff shell |
| PLT | Platform operations and subscriptions | Operator authentication policy, tenant metadata/support actions, plans and allocation, optional provider webhook adapter, capacity monitoring | F1, F2, F6, F7, platform policy; approved email/provider for relevant actions | Operator; onboarding/site/CRM consume published plan state, not provider internals |
| INT | Approved integrations and jobs | Email transport, provider adapters, scheduled jobs and retries | F6, vendor approvals and budget gate | Identity/invite mail, invitation, later reminders and billing |

## 3. Dependency graph

```text
                  F1 Identity/session              F3 Scoped data + schema
                          |                                  |
                  F2 Tenancy + policy <------> F6 Audit + jobs
                        / | \                             |
             F4 Assets F5 Registry F7 Entitlements       |
                  |       |       |                      |
                  +---+---+-------+----------------------+
                      |           |                      |
       F1/F2/F3/F7 -> ONB         WBL Builder -> publisher -> PUB Renderer
                      |           |                     |         |
                      |        F4 assets             live pointer |
                      |                             validation   |
                      |                                           v
                      |                        CRM Enquiry intake / leads
                      |                          | follow-ups / timeline
                      v                          v
       MKT + staff shell <--- TEN membership, settings, exports
                              |
       Platform operator -> PLT admin / allocation / support
                                    ^
                                    | approved integration only
                                  INT email / optional payment
```

**Interpretation:** `PUB` is deliberately a narrow, safe consumer. It must never import a staff-only write client or CRM table directly. Its only writes are validated public form intake, rate/audit controls, and the narrow publication/cache mechanism it owns. `CRM` receives the enquiry contract and independently applies staff access rules. `WBL` owns the snapshot state, while the public rendering contract is shared.

## 4. Feature dependency matrix and phase gate map

Priority: **P0 = MVP pilot**, **P1 = before public launch**, **P2 = post-launch**. A row may have dependencies whose priority is lower only if the dependency is truly required; these tables use an explicit **hard** vs **integration** distinction. Phases are defined in [08 — Execution Roadmap](08-Execution-Roadmap.md).

| Feature | Priority | Hard prerequisite modules/features | Runtime integration or enabler | Roadmap phase |
|---|---|---|---|---|
| F0 Shared accessible UI | Foundation | Approved design tokens | MKT, all staff modules | 1 |
| MKT-01 Landing and entry points | P1 | MKT, F0, ONB entry contract | F7 for current plan copy | 8 (draft entry point can be exercised in 2) |
| MKT-02 Plan/policy information | P2 | MKT, F0, F7 plan catalog, approved policy text | TEN-04, PLT-02 | 8 |
| ONB-01 Identity flows | P0 | F1, approved email/auth configuration | F2, F6 | 2 |
| ONB-02 Workspace creation | P0 | F1, F2, F3, F7, ONB-01 | WBL starter site contract; CRM default stages | 2, 5 |
| ONB-03 Guided onboarding | P0 | ONB-01/02, server-side site/checklist state | WBL-01, WBL-07, TEN-01 | 2–5, gate at 6 |
| WBL-01 Template gallery | P0 | F5, WBL draft/site contract | ONB-02 starter draft, PUB template smoke tests | 3, publication 4 |
| WBL-02 Logo/favicon assets | P0 | F4, F7 asset limits, F6 | WBL-03/04, WBL-07 | 3 |
| WBL-03 Theme controls | P0 | F5, WBL draft save | WBL-04/06/07 | 3–4 |
| WBL-04 Page composition | P0 | F5, WBL-01/03/06 | WBL-07, PUB-02 | 3–4 |
| WBL-05 Page and navigation management | P0 | WBL-04/06, F5 | WBL-07, PUB-01/04 | 4, 8 for redirects |
| WBL-06 Draft save/preview/recovery | P0 | F3, WBL draft contract, F5 | WBL-01/03/04, PUB shared renderer | 3–4 |
| WBL-07 Publication and rollback | P0 | WBL-06, F5, F6, F4 | PUB-01/02, live cache/version contract, ONB-03 | 4 |
| WBL-08 Unsaved/destructive safeguards | P0 | F0, WBL-06/07 | All WBL mutations | 4 |
| PUB-01 Host-to-tenant render | P0 | F5, approved DNS/host runtime, WBL-07 | PUB-02, F7 tenant status | 4 |
| PUB-02 Responsive/accessible pages | P0 | F5, PUB-01, public snapshot contract | WBL template and asset preview parity | 4 |
| PUB-03 Enquiry submission | P0 | PUB-01/02, F3, F7, F6 abuse controls | CRM enquiry inbox contract | 5 |
| PUB-04 Metadata/indexing/redirects | P1 | PUB-01/02, F5, WBL-07 | WBL-05 navigation | 8 |
| PUB-05 Custom domain connection | P1 | PUB-01, F7 domain entitlement, approved host service | TEN-01 hostname settings, F6 | 8, commercial gate |
| CRM-01 Leads list/detail | P0 | F2, F3, F6, F0, CRM core schema | ONB-02 defaults, PUB-03 for source | 5 |
| CRM-02 Lead create/edit/dedupe | P0 | CRM-01, F2, F3, F6 | PUB-03 and CRM-03 link; uniqueness tests | 5 |
| CRM-03 Enquiry inbox/conversion | P0 | CRM-01/02, PUB-03 contract, F6 | Duplicate safe transition; optional invite/mail later | 5 |
| CRM-04 Follow-ups/timeline | P0 | CRM-01/02, F3, F6 | CRM-03, F7 limits | 5 |
| CRM-05 Notes/tasks/appointments | P1 | CRM-01/04, F3, F6 | CRM timeline; no paid calendar service | 8 |
| CRM-06 Pipeline configuration/outcomes | P1 | CRM-01/04, F2, F3, F6 | CRM-03 conversion and CRM-04 queue | 8 |
| CRM-07 CSV import/export | P1 | CRM-02/04, F2, F3, F6, F7 | Safe downloads, sanitisation, idempotent batches | 8 |
| TEN-01 Tenant settings/switcher | P0 | F2, F3, F6, F0 | WBL hostname/site settings; ONB-02 | 2, 4, 8 for domain setting |
| TEN-02 Invitations/member roles | P0 | F1, F2, F6, approved email | Assignment checks in CRM, publish permission | 6 |
| TEN-03 Audit views | P1 | F6, F2, F3, F7 redaction | WBL/CRM/platform sensitive events | 8 |
| TEN-04 Entitlements/export/closure | P1 | F7, F6, F2, approved data policy | Export service, PLT-01/02, PUB status | 8 |
| PLT-01 Tenant directory/support | P0 | F1/F2 platform policy, F6, F3 | F7 allocation/status, PUB/CRM suspension gates | 6–7 |
| PLT-02 Plan allocation/lifecycle | P0 | F7, F3, F6, F2 | ONB-02, WBL/PUB/CRM limit gates, PLT-01 | 7 (F7 foundations in 1) |
| PLT-03 Approved online checkout/webhook | P2 | PLT-02, F7, F6, approved payment provider | INT payment adapter, tenant billing UX | 12 |
| PLT-04 Operations capacity dashboard | P2 | F6, F7, PLT-02, measured provider telemetry | INT usage checks and approved alerts | 12 |

## 5. Release slice and critical path

**First private pilot critical path:** approved zero-cost providers → F1/F2/F3 security boundary and F7 plan gate → F4/F5 safe assets/content → WBL draft → PUB public snapshot → PUB-03 enquiry → CRM-01..04 → TEN-02 invitations → PLT-01/02 operator actions → acceptance tests and staged backup/restore. `ONB-03` closes the loop once the relevant steps exist; `MKT-01` is promoted to P1 for public launch.

**Pre-public-launch critical path:** MKT-01/02, PUB-04/05, CRM-05/06/07, TEN-03/04, and any free-tier or security findings from the private pilot. The public-launch gate is not met simply because a pilot link worked.

**Post-launch critical path:** PLT-03 is unlocked only by an approved payment contract and PLT-02; PLT-04 depends on measured usage telemetry. Additional notifications, reporting, or analytics must consume these stable contracts rather than change the tenant model.

## 6. Change-control checks

When a proposed feature spans two modules, identify its owning module, the contract it consumes, and whether it introduces a new dependency. Reject a design that lets a component read another module’s table directly or relies on UI hiding as a permission. When adding a new shared module, document its owner, scope, contract, security rules, tests, and rollback. The feature inventory remains authoritative for priority; changes to priority or dependency order require the roadmap gate owner to approve them.
