# 00 — Experience Map and Information Architecture

**Scope:** proposed UX architecture for all seven requested experiences. Product baseline: [UrmiNexus Product Blueprint](../urminexus/00-Product-Blueprint.md). No UI is implemented.

## 1. The experience model

One platform does not mean one visual context. Staff, operators, visitors, and students need different navigation, authority, and branding. Each surface has one clear owner and a deliberately narrow handoff to another surface.

| Surface | Person and visual context | Entry | Success and handoff |
|---|---|---|---|
| **X1 Marketing** | Prospective consultancy owner; UrmiNexus identity | Public platform root and campaign links | Understand the product, compare applicable plan information, then go to account creation or sign-in. |
| **X2 Onboarding** | New user without a current workspace | Sign-up/sign-in; invitation acceptance | Verified identity, atomically created workspace, and an editable draft. Handoff to staff shell and builder. |
| **X3 Staff workspace** | Consultancy member with a selected membership and capability | Sign-in and workspace switcher | Find or create a lead, respond to an enquiry, complete a follow-up, manage permitted workspace tasks. Handoff to builder for authorised website work. |
| **X4 Website builder** | Owner or authorised editor in a selected workspace | Workspace **Website**, onboarding checklist | Save a draft, preview it, pass checks, and explicitly publish or roll back. Handoff to the public renderer. |
| **X5 Public consultancy site** | Prospective student, guardian, or referrer; consultancy identity | Platform subdomain or verified custom domain | Read the published site and submit an enquiry. Handoff to that tenant's inbox only after durable receipt. |
| **X6 Platform admin** | UrmiNexus operator; platform identity, not tenant staff styling | Separately authorised operator entry | Find a tenant or plan record, understand status, perform a permitted and audited action. No automatic CRM access. |
| **X7 Student portal** | Explicitly invited student or guardian; consultancy identity plus platform attribution | A verified invitation or sign-in for a specific consultancy relationship | See only the shared information and updates intended for them. No implicit access to staff tools or other students. **Added proposal.** |

### Never merge these contexts

- **Identity is global; authority is scoped.** A user with membership in two consultancies switches the selected workspace and sees the new scope before operating. The switcher is not a role selector or a way to discover other workspaces.
- **Current workspace is always named.** The desktop shell shows it in the top context bar and on the document title where practical. The mobile drawer has the same context before navigation. On the account screen, the current workspace and invitation relationship are explicit.
- **Platform operators are not tenant owners.** Platform admin navigation omits Leads, Enquiries, Student records, and customer contact fields by default. A future, separately approved time-boxed support access would be another reviewed design, not a hidden link.
- **Visitors and students are not staff users.** Public pages never link to a tenant's internal CRM. A student's relationship is separate from staff membership. An invitee or sign-in must not grant staff access to another consultancy.
- **Student portal scope is not baseline.** The original blueprint deliberately defines students/guardians as visitors and enquiry submitters. X7 needs an approved product change; see [Student Portal](10-Student-Portal.md).

## 2. Host and URL model

The following route families are **proposed information architecture**, not working routes or a mandate for a particular framework. A route can share components across experiences without sharing authorisation or data access.

| Context | Proposed route or host | Guardrail |
|---|---|---|
| Marketing | `urminexus.example/`; `/pricing`; `/sign-in`; `/sign-up`; `/privacy`; `/terms` | Marketing root is the platform domain, not a tenant's public website. |
| Authentication | `/sign-up`, `/verify-email`, `/sign-in`, `/forgot-password`, `/reset-password`, `/invite/{invite-reference}` | Invitation references are single-use capability material; never display or log them as ordinary tenant IDs. |
| Workspace onboarding | `/onboarding` | One authenticated user, one requested workspace creation; a successful retry cannot create a second workspace. |
| Staff workspace | `/app/{workspace}/home`, `/leads`, `/enquiries`, `/follow-ups`, `/settings`, `/members`, `/billing` | The URL is a locator, never proof of membership. Server-side scope governs the response; unsupported tabs are absent or disabled with an explanation. |
| Website builder | `/app/{workspace}/website/templates`, `/pages`, `/editor/{page}`, `/theme`, `/domains`, `/history` | Editing a draft never changes a public URL. Preview is protected and non-indexable. |
| Public consultancy website | `{workspace}.sites.urminexus.example/{slug}` or an explicitly verified custom hostname | The hostname identifies the site; no client-supplied tenant field changes destination. Only the live snapshot is public. |
| Platform admin | `admin.urminexus.example/`; `/tenants`, `/plans`, `/support`; separate operator sign-in | No implicit cross-tenant route parameter from the staff shell. Operator policy and audit are enforced on the server. |
| Student portal | `student.urminexus.example/` or an approved student route; portal links are shared by the consultancy | Host, route, and context help distinguish it from staff; they do not replace session/access checks. Exact host strategy is pending. |

## 3. Sitemaps by surface

The following trees describe visible primary navigation, not every state or modal. Counts refer to distinct screen patterns in the [Screen Register](11-Screen-Register.md).

### X1 — Marketing

```text
Platform public home
├── Product overview (principles, honest product boundaries)
├── Plans / pricing (catalog-backed when enabled; otherwise a truthful availability state)
├── Resources / policies (privacy, terms, cancellation)
├── Sign in ──> existing account or recovery
└── Create account ──> X2
```

### X2 — Account and onboarding

```text
Sign up / Sign in ──> Verify email (when required) ──> Create workspace
                                                      ├── Starter draft created
                                                      └── Guided setup
                                                          ├── Workspace details
                                                          ├── Choose a template
                                                          ├── Edit brand and content
                                                          ├── Preview
                                                          └── Publish ──> X5
Invitation acceptance ──> Join assigned workspace ──> X3
```

### X3 — Consultancy workspace

```text
Current workspace context (name, role, switcher)
├── Home dashboard
├── Follow-ups (Due / Overdue / Upcoming)
├── Leads (list, detail, create/edit, duplicate review, import/export where enabled)
├── Enquiries (inbox, detail, explicit convert or link to lead)
├── Website ──> X4
├── Team (members and invitations; owner transfer)
└── Settings
    ├── Workspace and brand settings
    ├── Website, hostnames, redirects and domain connection
    ├── Plan and entitlements (including export)
    ├── Activity (audit, P1)
    └── Account / sign out / switch workspace
```

### X4 — No-code website builder

```text
Website overview (live state, draft state, pending publication)
├── Pages and navigation
├── Editor (Sections | Content | Design | Preview)
│   ├── Section insertion and reordering
│   ├── Theme settings and brand assets
│   └── Preview at desktop / tablet / mobile
├── Templates
├── History (saved drafts, live snapshots, rollback)
├── Hostnames and domains
└── Publication checks ──> Publish confirmation / result ──> X5
```

### X5 — Public consultancy website

```text
Published tenant home
├── Programmes / services (tenant content)
├── About (tenant content)
├── Contact or enquiry form
├── Additional published tenant pages
└── Footer: contact, privacy, applicable policy links

Neutral public states: not found; unpublished; temporarily unavailable
Protected preview: draft rendering with visible preview identification
```

### X6 — Platform admin

```text
Platform admin home
├── Tenants (directory, status and quota summary)
│   ├── Tenant metadata
│   ├── Support case
│   ├── Suspend / reactivate (reason and consequence)
│   └── Plan allocation
├── Plans and catalog
├── Capacity (P2, only when measured data is available)
└── Operator account / sign out
```

### X7 — Student portal (added proposal)

```text
Student portal sign-in / invitation
└── Consultancy relationship (only where authorised)
    ├── Home: next update and actions
    ├── My updates: requested information or status shared by staff
    ├── My enquiries: user's own submissions and provided receipt reference
    └── Account / privacy / sign out
```

## 4. Navigation and shell rules

| Pattern | Desktop | Tablet | Mobile |
|---|---|---|---|
| Marketing | Logo, 3–4 public links, Sign in, Create account | Condensed horizontal navigation | Logo, Menu button, full-screen sheet; primary CTA remains easy to find |
| Onboarding | Single centred task column, small stepper or checklist, no workspace shell | Same single task column | Single column, steps stack or wrap; actions full width when needed |
| Staff shell | 240 px sidebar, 60 px context bar, primary content | Collapsed icon rail with names in drawer or compact labelled rail, 48 px touch targets | Top bar with Menu, current workspace name and account menu; off-canvas drawer |
| Builder | Builder top bar plus three working columns (navigator, editor, preview) | Preview toggled or stacked; navigator and editor as sheets | One task at a time: Pages → Section → Content; full-width preview as a separate mode; no free-canvas drag requirement |
| Public site | Horizontal navigation and enquiry CTA | Same hierarchy, fewer spacing tokens | Menu button and stacked content; enquiry action reachable |
| Platform admin | Compact operator sidebar, persistent scope badge, metadata-only rows | Sidebar collapses; tables become stacked records | Stacked metadata cards and a clearly distinguished operator context |
| Student portal | Short navigation for the current consultancy relationship | Condensed horizontal tabs | Bottom or menu navigation, account controls still keyboard reachable |

The staff shell's primary nav order is **Home, Follow-ups, Leads, Enquiries, Website, Team, Settings**. Counts are displayed only when known, current, and relevant to the user's scope. Do not display a red unread count that includes records the user cannot see. A mobile “sticky footer” must not cover focused inputs, the on-screen keyboard, or system safe areas.

### Context and action hierarchy

1. **Persistent context:** workspace or consultancy name, selected relationship, status (when material), account identity. Use concise labels with icons, not a logo alone.
2. **Local task:** page title, one primary action, secondary actions in a visible menu. Destructive actions are separated and name their consequence.
3. **Global interruptions:** one non-blocking banner for a plan limit or expired state; a modal only for a decision that blocks the current operation. Do not stack multiple alerts for the same cause.

## 5. Cross-surface handoffs

| Trigger | Source → destination | Information carried | What must not happen |
|---|---|---|---|
| “Create your workspace” | X1 → X2 | Intended public signup route, no authority grant | Marketing CTA must not create a tenant or imply a subscription is paid. |
| First publish | X2 → X4 → X5 | Saved draft, selected workspace, verified capability | Returning from the public site does not discard the draft; preview/publish remains a deliberate action. |
| “Respond to enquiry” | X3 or website mail → X3 inbox | Authorised enquiry reference after sign-in | Public confirmation is not a notification that a counsellor contacted the visitor. |
| “Edit website” | X3 → X4 | Selected tenant and site context | A dashboard link does not grant content or publish permission to a viewer. |
| Open public site | X4 → X5 | Chosen live or preview view | Editing mode cannot be mistaken for the public snapshot; preview is labelled and noindex. |
| Operator support case | X6 → approved contact or policy | Safe tenant metadata, support reference | The support screen must not silently expose lead contacts or message bodies. |
| Invitation to student portal | Tenant-approved flow → X7 | Specific invitation and permitted relationship | Accepting a student invitation never creates staff membership or enables access to another student's records. |

## 6. UX acceptance gates for implementation

These are **planned design acceptance checks**, not claims of achieved results.

- **Context:** In a multi-membership test, switching workspaces changes every visible scope and the next request is denied for unselected tenants. An operator cannot reach tenant contacts via normal platform navigation.
- **Draft integrity:** Navigating away from an unsaved editor draft produces a clear recovery choice. A failed save preserves unsaved input. A publish validation failure keeps the previous live snapshot.
- **Public integrity:** An unpublished, preview, suspended, or unknown host never serves draft or another tenant's data. Brand colour variation is limited to approved tenant surfaces.
- **Responsive fit:** Representative flows are reviewable at **360, 768, and 1440 px** with no unintended horizontal scroll; tables are either adapted or explicitly scroll-contained with a usable alternative.
- **Keyboard and assistive use:** Keyboard reaches every primary flow; dialogs trap focus while open and restore it on close; errors are linked to fields; colour is not the only signal.
- **Truthful state:** Success appears only after the server confirms the action. Disabled features show the reason and recovery path; plan/entitlement messages reflect authoritative state. An extension never presents itself as a live service.
