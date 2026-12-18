# 08 — Platform Super-Admin Dashboard

**Experience:** X6 · **Audience:** authorised UrmiNexus operators · **Blueprint:** `PLT-01` and `PLT-02` (P0); `PLT-03` and `PLT-04` (P2).

This is a **platform operations console**, not a master copy of customer CRM. Its normal views expose tenant metadata, entitlements, quota summaries, status, and support notes. Every status or allocation change has a reason, actor, time, and before/after evidence. Platform authority is separate from tenant membership; navigation visibility is not the enforcement mechanism.

## 1. Navigation and visual context

- **Separate shell:** operator sign-in and platform routes; a short left rail with Overview, Tenants, Plans, Support (if a standalone support queue is approved; otherwise cases belong to a tenant), Capacity (P2), Account. A clear **UrmiNexus operator** scope label stays visible in the top bar. Use the same mineral ink/token family as the platform, but not the tenant workspace navigation or tenant brand.
- **Security boundary:** default rows never include lead contacts or enquiry bodies. No “Open CRM” link. No impersonation control in the P0 design. Future time-boxed support access is separately reviewed, scoped, and audited; it is not implied by an operator badge.
- **Layout:** desktop compact rail with metadata tables. Tablet rail collapses to labelled menu; cards remain readable. Mobile uses stacked tenant/plan records and full-width controls, with operator scope repeated in the header. No data-dense wide table is forced into the mobile viewport.

## 2. Screen ADM-01 — Platform overview

**Primary action:** **Find a tenant** for routine support; otherwise no mandatory call-to-action. **Wireframe:** [Design Board, X6 — Platform admin](UrmiNexus-Design-Board.html#x6) shows the directory shell.

- **Summary row:** counts of active/paused/suspended tenants and support cases pending, with a short scope/time/freshness caption. Do not claim these are live if there is no actual telemetry. **Capacity (P2)** is shown as **Not enabled** or omitted until approved measured data exists; never fabricate usage, costs, or an uptime number.
- **Attention list:** tenants near approved allocation thresholds or approaching expiry, with a reason and safe next step. Thresholds are shown as measured data only if there is a real source. Show date/time freshness and label estimates separately.
- **Recent platform activity:** safe redacted changes with action, tenant, operator and time, only if implemented. Empty/loading/error states belong to this region; a metrics fetch failure must not block a static help/contact link.

## 3. Screen ADM-02 — Tenant directory

**Wireframe:** [Design Board, X6 — Platform admin](UrmiNexus-Design-Board.html#x6) (desktop). **Primary action:** **Open tenant summary** (metadata). Secondary actions remain inside the record.

- **Filters:** search by approved safe tenant identifiers (name, slug, tenant ID as appropriate); status filter; pagination. Do not make contact name/email a search key on this directory. Result count says **“Tenants shown”**; no matching results → **Clear filters**; empty tenant list → explanation that none exist.
- **Columns:** Tenant name and public address; status with symbol + text; plan and current allocation period; quota/health summary or **Not measured**; latest relevant event. No lead count that reveals contact information; a usage number must be authorised, scoped and current.
- **Rows:** responsive cards at mobile with the same essential fields. Use **Open** with a tenant-specific accessible name. Error retains filters and shows retry. Loading shows neutral skeleton rows; no blank-state flash. Empty or forbidden access is not disguised as “no tenants.”

## 4. Screen ADM-03 — Tenant summary, status and support case

**Wireframe:** [Design Board, X6 — Platform admin](UrmiNexus-Design-Board.html#x6). **Primary actions:** **Open support case** if an authorised case needs recording; **Suspend tenant** or **Reactivate tenant** only when permitted and appropriate.

- **Header:** tenant name, slug/hostname (when approved), platform tenant ID, status badge and last updated. Plan and current period shown separately from status; expiry is not silently treated as a permanent suspension reason.
- **Metadata blocks:** entitlement summary, quota/usage with freshness and estimation status, public site state (published/unpublished), hosting/domain mapping state, and support case status. These are platform-safe facts. No default list of leads, staff personal emails, enquiry messages, exports or private files.
- **Support case:** short category, approved note, affected object and outcome; identify the operator and time. Notes are metadata; never paste an enquiry body or sensitive customer data. A case is not a back door into customer records. Save in flight → pending label; failure keeps text; success is confirmed. If support-case creation is unavailable, show the limitation rather than an inactive blank text box.
- **Suspend:** a confirmation dialog states scope, consequence (public write/form restrictions, publishing restrictions, export behavior per approved policy), and requires a reason. **Cancel** is the default safe focus; confirm reads **Suspend tenant**. In-flight state prevents repeats. Success displays the resulting status and audit reason; an access or transition conflict leaves the prior state intact.
- **Reactivate:** a separate action with a reason and a warning if unresolved policy or allocation conditions remain. It does not silently reactivate a cancelled subscription. A stale or duplicate action does not restore the wrong state.
- **Responsive:** summary blocks stack, status and safe actions lead, then entitlement and support sections. Long reasons wrap; dialogs do not overflow the phone width. Tab order follows visible structure.

## 5. Screen ADM-04 — Plans and tenant allocation

**Primary action:** **Create plan** for a permitted catalog operator; inside a tenant, **Assign plan / allocation**. **Blueprint:** `PLT-02` P0. **Wireframe:** [Design Board, X6 — Platform admin](UrmiNexus-Design-Board.html#x6) includes a representative allocation panel.

### Catalog

- Plan rows show name, currency, billing interval/price if applicable, active state, limits, and applicable plan version. A plan definition can be free/pilot or carry commercial values; do not display a fabricated price or payment status. **Create / Edit plan** uses a focused form with name, entitlement limits, and active state. Saving a catalog update must not silently rewrite an already running period; show the effective scope and any impact on new allocations.
- Limit fields use labels like **Pages per site**, **Members per workspace**, **Assets per tenant**, with numeric values and a short meaning. Do not ask operators to enter a vague “plan level” instead of the actual entitlements. Display validation before commit. A catalog save conflict preserves entered values.
- Inactive plans are not selectable for a new allocation unless an approved explicit policy says so; if a plan is unavailable, explain rather than letting a click fail without context.

### Allocation record

- **Fields:** tenant (confirmed), plan/version, start date/time and period end in an explicit timezone, allocation status, and approved reference to an offline settlement or free allocation if present. Do not fabricate an online payment receipt. Clearly label **Offline settlement recorded separately** or **No online payment** as applicable.
- **State actions:** assign, activate, cancel, expire/re-subscribe where permitted. Each dialog states the old and new state, affected capability and whether exports remain allowed. Cancellation is not deletion; duplicate or stale requests cannot silently reactivate. A success result shows the new effective period and the operator action evidence, not just a checkmark.
- **Exceptions:** overlap/conflict in allocation → show existing period and explain required resolution; end date invalid → field error; network failure → keep draft inputs and allow checking current record before retry. Read-only or unauthorised operators see no active mutation controls and are denied server-side.

## 6. Screen ADM-05 — Capacity and online billing extensions (P2 only)

- **Capacity dashboard:** deliberately not shown in the P0 wireframe as populated data. When separately approved, it adds measured provider use, the cap and freshness, with estimates labelled, 80%/95% thresholds, pending support and expiry states. No raw contact data. Alert text identifies resource, tenant where appropriate, date and threshold. Unknown → **Not measured**, not zero.
- **Online subscription provider:** no active “Buy” or provider activation in P0. If `PLT-03` is later approved, checkout lives in an approved billing journey, with state based on verified provider events and honest pending/refund/cancel outcomes. No fake payment success, card data entry, or “synchronised” indicator in the current design.

## 7. Platform states and safety

- **Operator access:** a signed-in tenant owner trying an admin route gets a neutral denial, not the admin shell. Platform role revocation applies to new requests. Operator sign-in must not grant an arbitrary tenant workspace.
- **Loading/error:** list/page skeletons are labelled. Error responses use safe correlation references, not stack traces or provider secrets. A stale page's action asks for a fresh check before a status transition.
- **Audit:** visible action result and reason are confirmed only after the authoritative mutation. An audit failure that means an action cannot be safely attributed blocks or rolls back that action according to the approved architecture; the UI must not claim success when only the audit failed.
- **No leaked content:** an operator can diagnose without reading students' messages. If a future approved capability permits narrow access, that is a separate product decision with scope, expiry, and user-visible evidence, not a footnote to this design.
