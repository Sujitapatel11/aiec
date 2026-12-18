# UrmiNexus — User Personas and Journeys

**Version:** 1.0 · **Baseline date:** 17 December 2026  
**Status:** Proposed personas, not observed research findings

## 1. How to read the personas

These are planning archetypes for an education-consultancy SaaS. They are not demographic profiles of actual AIEC employees or customers. There is no claim that interviews, observation, analytics, or representative sampling have occurred. AIEC is the first planned reference tenant; any findings from AIEC must be labelled as provided evidence or discovery, not imported from these archetypes.

| Persona | Relationship to the product | Main success measure | Key constraints |
|---|---|---|---|
| Platform operator | UrmiNexus team | Tenants can onboard and operate without manual database work, cost surprises, or access incidents. | Small team, no assumed paid support or 24×7 staffing, limited free-tier headroom. |
| Consultancy owner | Tenant owner; may be its only staff member | A credible public website and a visible follow-up pipeline without technical help. | Time is scarce; cannot review a security failure they cannot see. |
| Office administrator | Tenant admin or manager | Accurate leads, clear ownership, useful reports, safe access for staff. | Needs predictable workflows and clean hand-offs, not a CRM configuration project. |
| Counsellor | Staff user, often field-based | Quick capture, an obvious next action, and a useful daily queue. | Mobile or low-bandwidth access matters; cannot afford duplicate entry or accidental data exposure. |
| Public visitor | Prospective student, guardian, or referrer | Understand services, trust the consultancy, send a relevant enquiry successfully. | May use a phone, assistive technology, or an unreliable connection; does not know UrmiNexus’s internal structure. |

### Persona 1 — Platform operator

**Goals:** Approve a new tenant safely; respond to a support case; see resource headroom; act quickly on a publishing or access problem without reading raw customer records.

**Current likely obstacles:** Each provider has a different interface and plan limit; manual direct-database fixes are dangerous; a free tier can pause or cap a service. These are anticipated implementation risks, not claims about current UrmiNexus operations.

**Behaviours and needs:** Can handle technical work, but needs routine support actions in an authorised, auditable product surface. Needs a reason field on suspension and a clear view of which capability an operator can use.

**Product fit:** L1/L7 platform surfaces and L2 onboarding. **Success:** an operator can diagnose and act on an entitlement or status issue without direct database edits.

**Anti-goal:** A shared superuser console that silently turns every support request into unrestricted access to student contact data.

### Persona 2 — Consultancy owner

**Goals:** Launch a professional site quickly, update services without a developer, see which enquiries need attention, invite staff, and know which plan features are available.

**Current likely obstacles:** Has content scattered across documents and messages; may not know how to set DNS or create brand files; may not know which website claims need evidence.

**Behaviours and needs:** Starts on a phone or laptop with a short onboarding window. Needs sensible defaults, a clear publish state, and visible previews. Needs confidence that an edit is not live until they choose publish.

**Product fit:** L2 onboarding, L3 builder, L6 owner controls. **Success:** within the first session, a consultant has a real website and can log an enquiry.

**Anti-goal:** A long form that requires 20 settings before seeing anything, or a template editor that can damage the live site.

### Persona 3 — Office administrator

**Goals:** Assign enquiries, ensure follow-ups do not fall through, find records quickly, invite staff with appropriate roles, and export permitted data for business operations.

**Current likely obstacles:** Duplicate contacts and inconsistent next-action notes; work is dependent on one person’s inbox; reassignment is unclear.

**Behaviours and needs:** Uses a desktop for most of the day and needs filters and a predictable workflow. Values status history and ability to correct a mistake. Needs to understand the difference between deactivating a member and removing a lead.

**Product fit:** L5 CRM and L6 roles/settings. **Success:** every new enquiry has a named owner and next step.

**Anti-goal:** An admin can read every record from every workspace, or a re-import silently destroys an existing record.

### Persona 4 — Counsellor

**Goals:** Record who they spoke to, capture interest and notes, set a follow-up, and finish overdue actions quickly.

**Current likely obstacles:** Repeated data entry; no clear queue; unsuitable layout on a phone; uncertainty whether a lead is theirs or their colleague’s.

**Behaviours and needs:** Captures leads between appointments; needs labels and statuses that reflect the way the consultancy actually works. Needs to reschedule rather than falsify a completion. May need a manager to reassign records.

**Product fit:** L5 assigned-scope CRM; limited L3 editing only if granted. **Success:** a lead and first follow-up are created without training beyond a brief task demonstration.

**Anti-goal:** A field-only staff member can see or modify a colleague’s records without a role that grants that scope.

### Persona 5 — Prospective student, guardian, or referrer

**Goals:** Determine whether the consultancy offers relevant guidance, find a trustworthy contact route, and send a complete enquiry with confirmation.

**Current likely obstacles:** Vague services, inaccessible forms, slow pages, unclear next steps, or submitting a form that never reaches anyone.

**Behaviours and needs:** Reads on a phone; may navigate by keyboard or screen reader; may revisit from a different device; needs clear language about consent and contact.

**Product fit:** L4 public renderer and forms. **Success:** the visitor can read the offered services, find the enquiry form, and receive an accurate confirmation; a repeat submission does not generate unmanaged duplicates.

**Anti-goal:** A site that asks for sensitive documents before the consultancy has determined it needs them, or a page that displays another tenant’s brand because of a cache or routing error.

## 2. Journeys: normal path, exception, and completion evidence

Each journey identifies the path, a realistic exception, and the state that proves it completed. Timings are acceptance targets for tests, not promises about user behaviour. “L1–L7” refer to the seven layers in the PRD.

### J1 — Platform operator prepares a pilot tenant (L7 → L2 → L6)

**Precondition:** The operator has reviewed the required policies, confirmed the chosen vendors, and understands the plan allocation. There is no public payment requirement.

1. The operator prepares or approves a pilot plan allocation and checks the relevant limits and expiry. The action is attributed to the operator.
2. A pilot owner registers, verifies their account, names their workspace, and picks an unused subdomain. The workspace begins unpublished.
3. The operator, if helping, can see tenant status and plan information. Any technical problem is recorded against a support case; the operator does not change customer records in the database.
4. The owner chooses a template, previews it, and publishes. The operator can see the published state and quota use without reading enquiry bodies.
5. A website enquiry arrives, so the operator can verify the public-to-tenant path without opening customer contact data in the admin directory.

**Exception:** The selected subdomain becomes unavailable before submission. The server refuses the collision without leaving a half-created workspace, and the user can choose another slug. **Completion evidence:** audit entries exist for allocation and activation; owner is the only tenant owner; the new site returns the expected content; no manual data edit was needed. **Covers:** `PLT-01`, `PLT-02`, `ONB-01`–`ONB-03`, `WBL-01`–`WBL-07`.

### J2 — Consultancy owner launches its first site (L1 → L2 → L3 → L4)

**Precondition:** A verified user with no current workspace membership; a supported device and browser; email delivery is working.

1. From the landing page, the owner signs up and verifies their email if required. A failed delivery explains how to retry without losing the account.
2. The owner creates “Example Education Consultancy” and chooses an unused subdomain. The workspace contains a draft and default CRM stages, but no public site yet.
3. The onboarding checklist opens. The owner chooses a template and enters the builder. They replace the sample consultancy name and core service copy, set a primary colour, upload a logo and favicon, and add a short FAQ.
4. The owner opens preview and checks the desktop and phone layouts. An accidental browser close followed by return shows the last saved edit; an unsaved change produces a warning.
5. The owner runs the publication check. A missing image is reported with the affected section. They fix it, preview again, and publish. The platform shows a success state only after the snapshot is stored.
6. The owner opens the public subdomain in another browser and sees the same published content without a signed-in session.

**Exception:** Email is delayed or the verification link expires. The user can request another delivery within rate limits; expired or replayed links do not grant access. **Exception:** An image is too large or not a valid image. The user sees the size/type requirement and retains the rest of the form. **Completion evidence:** published snapshot references the tenant’s assets; public response includes the new title and brand; no draft-only content is indexed; audit records the publish actor. **Covers:** `WBL-02`, `WBL-03`, `WBL-04`, `WBL-05`, `WBL-06`, `WBL-07`, `WBL-08`, `PUB-01`, `PUB-02`, `PUB-05` (later).

### J3 — Administrator manages staff access and work scope (L6 → L5)

**Precondition:** The owner or an authorised admin is signed in to the target tenant; the invitee has a valid email address.

1. The admin invites a counsellor and assigns the Counsellor role. The user receives a single-use invitation that expires under the published policy.
2. The invitee signs in or registers and accepts the invitation. The new membership is created for the inviting tenant only.
3. A test lead is assigned to the counsellor. The counsellor sees it and the next action. The admin confirms another counsellor cannot see it without the appropriate role/assignment.
4. The admin later promotes the counsellor to Manager. A subsequent request reflects the new permission without silently granting permissions in other tenants.
5. The owner removes the member or changes their role. The member’s access for new requests is denied immediately or within the documented revocation bound.

**Exception:** The same email already belongs to another tenant. The invitation does not merge their workspaces, and the user must select the correct active workspace. **Exception:** The admin tries to remove the only owner. The operation is blocked, with the required ownership transfer path. **Completion evidence:** role matrix tests, invite replay rejection, cross-tenant request rejection, and audit entries for invitation acceptance and change. **Covers:** `TEN-01`, `TEN-02`, `TEN-03`, `CRM-01`, `CRM-04`.

### J4 — Public visitor submits a website enquiry (L4 → L5)

**Precondition:** Tenant’s site is published, the form is enabled, and its destination exists.

1. A visitor reaches the tenant subdomain through a public link or search. Only the published site and its assets are visible.
2. The visitor reviews the programmes and opens the enquiry form. Required fields, privacy wording, and validation hints are visible.
3. The visitor submits a complete enquiry. The server resolves the tenant from the request’s hostname and form context, checks limits and form status, and persists the enquiry to the correct tenant.
4. The page confirms receipt and describes what the consultancy will do next. No “our team contacted you” message appears before a person actually makes contact.
5. The tenant receives a new enquiry in its inbox, assigns an owner, and converts or links it to a lead. The original message and source stay traceable.

**Exception:** The visitor double-clicks or retries after a timeout. Repeated valid submissions are handled without two uncontrolled leads; the visitor receives an accurate success or retry message. **Exception:** The consultancy’s form is disabled. The public form is not writable, and the page explains an alternate route if one is configured. **Completion evidence:** enquiry belongs to the resolved tenant; its public page path and timestamp are stored; no other tenant can retrieve it; the conversion history is visible. **Covers:** `MKT-01`, `PUB-01`, `PUB-02`, `PUB-03`, `PUB-04`, `CRM-02`, `CRM-03`, `CRM-04`.

### J5 — Counsellor follows up and records an outcome (L5)

**Precondition:** The counsellor has assigned access to a lead in their current tenant.

1. The counsellor opens the follow-up queue. It groups work as due and overdue using the tenant timezone and the current time, with text labels in addition to colour.
2. They open the lead, read the latest enquiry, and add an internal note. They set a call for the next morning and assign it to themselves.
3. On completion they mark the action complete and choose the new stage and reason if it changed. The history preserves the original due date and records the completion actor/time.
4. The action leaves the due queue. A later reschedule shows both actions in the lead timeline.
5. If the lead is lost, they record an approved reason. If converted, they record the outcome manually; nothing implies an automatic admission or invoice.

**Exception:** The counsellor has been reassigned access after opening the page. Their attempt to change the lead is denied, and the UI explains that their access changed rather than silently saving or exposing new data. **Completion evidence:** lead history and queue agree; completion, reschedule, loss reason, and authorization denials are auditable. **Covers:** `CRM-01`, `CRM-02`, `CRM-03`, `CRM-04`, `CRM-05`, `CRM-06`.

### J6 — Owner connects and verifies a custom domain (L3 → L4 → L6)

**Precondition:** A published platform subdomain works; the tenant has the custom-domain entitlement, or the operator explicitly declines it with an honest explanation; the owner controls the domain’s DNS.

1. The owner opens website settings and enters their hostname. The app validates the format and reservation rules.
2. The UI explains the required DNS record and shows a pending state. The owner adds it at their DNS provider.
3. The platform verifies hostname ownership and certificate readiness. It does not call the domain active on a successful DNS lookup alone.
4. Once both checks pass, the owner sees the active HTTPS URL and can test it. Existing content and links remain available.
5. Removing the hostname disables the mapping but does not delete the site; a transfer of ownership is explicitly verified rather than performed by the first claimant.

**Exception:** DNS is correct but the certificate is pending. The UI leaves the site inactive for that hostname and tells the owner to wait or re-check; it does not show a broken public state. **Exception:** The hosting provider charges for custom-hostname activation. With no budget approval, the owner remains on the platform subdomain. **Completion evidence:** validated mapping, certificate readiness, tested HTTPS response, and audit trail. **Covers:** `PUB-05`, `WBL-07`, `TEN-01`, `TEN-04`.

### J7 — Site needs correction or rollback after publication (L3 → L4)

**Precondition:** At least one successful published snapshot exists.

1. An owner or permitted editor modifies the draft. Visitors continue to receive the previous published snapshot.
2. The editor sees an error on an invalid section. They fix it or abandon the draft change. Nothing live has changed.
3. If the new version publishes but introduces a problem, an authorised user chooses a known-good previous version and rolls back.
4. The public page returns to the old snapshot within the normal propagation target. The current draft remains available for a future correction; the rollback is recorded with actor and reason.

**Exception:** A rollout is interrupted or retried. The operation does not produce a mixture of two snapshots, and a retry of the same publish action does not create duplicate history. **Completion evidence:** published content is restored and the history shows the original publication, the problematic publication, and rollback. **Covers:** `ONB-02`, `PUB-04`, `WBL-07`, `WBL-08`, `PUB-01`, `TEN-03`.

### J8 — Enquiry import and duplicate resolution (L5)

**Precondition:** An administrator/manager can import leads and has a prepared CSV. The feature is a `P1` pre-launch capability.

1. The user downloads or opens the supported template, maps the columns, and previews the import.
2. The preview shows accepted rows, invalid rows with reasons, and duplicates. No writes occur until the user confirms.
3. The user confirms. Each valid row is recorded with the import reference and normalised contact values; existing leads are not silently overwritten.
4. The user sees an accurate summary and can export the rejected rows to correct them. A retry does not blindly duplicate the first batch.
5. If a row cannot be saved because the user’s permission changed, the partial result is accurately reported and the original data is preserved.

**Exception:** The file contains text resembling a spreadsheet formula. Export neutralises it or warns the user; the platform does not execute it. **Completion evidence:** counts reconcile, an audit entry exists, and re-import results are deterministic. **Covers:** `CRM-02`, `CRM-07`, `TEN-03`.

### J9 — Plan expires, quota is reached, or tenant is suspended (L7 → L6 → L4)

**Precondition:** A tenant has an active plan allocation with an explicit end or resource limit. The owner knows the policy.

1. Before a cap is reached, the platform operator is alerted. The tenant’s owner sees a timely usage warning where appropriate.
2. At a content or record limit, the operation that would exceed it is blocked with the precise limit and available remedy. Existing records are not deleted.
3. At plan expiry, the policy’s read-only/grace state applies. Owners retain a permitted export route. The public website does not unexpectedly expose draft data.
4. For a policy or abuse suspension, the operator records a reason and affected status. A reactivation is another audited action, not an automatic side effect of editing a different field.
5. The owner cancels or chooses not to renew. The documented end-of-period and deletion path applies. An offline settlement, if any, is separately recorded; the app does not fabricate a payment success.

**Exception:** A payment provider is approved later and sends a duplicate or out-of-order event. Signed events are deduplicated and the resulting entitlement is derived from the latest authoritative event state. **Completion evidence:** an expiry, limit, suspension, and restoration drill changes only the intended capability; no public data or audit record is lost. **Covers:** `PLT-01`, `PLT-02`, `PLT-03`, `PLT-04`, `TEN-04`, `PUB-01`, `PUB-03`, `MKT-02`.

## 3. Discovery questions mapped to these journeys

| Topic | Question for a pilot or AIEC reference workshop | Evidence to record | Use |
|---|---|---|---|
| Launch | Which task must a consultancy finish on day one? | A facilitated walkthrough or recorded interview with consent. | Scope and onboarding checklist. |
| Operations | How are enquiries assigned, followed up, and closed? | An anonymised example lead, queue, and status flow. | CRM defaults and acceptance scenarios. |
| Website | Which pages and sections are essential to explain services? | Current public URLs or approved content examples; mark actual vs desired. | Initial template set and content schema. |
| Access | Who should see all leads, and who only sees their own? | Named roles and concrete permission cases, not names in public documentation. | Capability matrix and assignment rules. |
| Data | Which fields are truly needed, and how long are they kept? | Approved data inventory and privacy requirements. | Form fields, export, retention, deletion. |
| Domain | Do pilot consultancies need their own domains on day one? | Count and ability to change DNS; budget approval if necessary. | P1 custom-domain gate. |
| Cost | What are the pilot limits and what happens at the cap? | Pilot capacity assumptions and provider limit review. | Plan allocation and monitoring. |

**Sign-off:** A discovery finding must identify its source and whether it is a requirement, a preference, or an assumption. Where no evidence exists, the PRD baseline applies and the unresolved question remains visible in the roadmap.
