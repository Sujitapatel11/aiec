# 05 — Consultancy Workspace Dashboard

**Experience:** X3 · **Audience:** Owner, Admin, Manager, Counsellor, Viewer (scoped) · **Blueprint:** `TEN-01`–`TEN-04`, `CRM-01`–`CRM-07`, related `WBL-01`–`WBL-07`.

The staff workspace is a focused operating environment for a **selected consultancy**, not a generic analytics template. Its core loop is: **notice an enquiry or due action → open the lead → record the next step**. Website and member administration support that loop. No values or customer names in the examples are claims about AIEC.

## 1. Shell and navigation

**Desktop wireframe:** [Design Board, X3 — Workspace](UrmiNexus-Design-Board.html#x3); **narrow/mobile layout:** `board-workspace-mobile`.

- **Left rail (240 px, dark mineral ink):** UrmiNexus brand mark at top; workspace name/role; grouped navigation Home, Follow-ups, Leads, Enquiries, Website, Team, Settings. Icons and labels, visible selected item, keyboard-focus ring. Plan or grace notice appears in the content area and on the account/plan view rather than as a permanent red badge.
- **Top context bar (60 px):** breadcrumb or page title; workspace switcher labelled with current workspace; account menu. The switcher lists only verified memberships and clearly marks current scope. Never include a “search all tenants” control.
- **Main:** warm canvas with a bounded max-width content column; white cards and tables; clear page title and one task-relevant primary action. Navigation actions appear only when the user has the capability; server rejects unauthorised mutations regardless.
- **Tablet:** narrow labelled icon rail if usable or drawer-based navigation with a persistent menu button. Context stays visible; main area stays at least 600 px wide at 768 px.
- **Mobile:** top bar with Menu, workspace name (truncated with accessible full name), account control. Drawer repeats workspace and role at its top. Main content uses 16 px gutters and stacked cards. Primary action can be a full-width button, but not a floating button obscuring content or the keyboard.

## 2. Screen WS-01 — Workspace home / dashboard

**Purpose:** orient the user to current work and get to the next action. **Primary action:** **Add lead** for permitted users; otherwise an available task such as **Review enquiries** for read-only or scoped users.

1. **Page header:** “Good morning, [name]” or simpler neutral “Home.” Workspace name and role context are already in the shell. Subheading states the scope: “Your assigned work” vs “Workspace work.”
2. **Urgent work strip:** overdue follow-ups and new enquiries relevant to the user’s scope. Each item links to its list, with counts qualified by the current scope. Never show an all-tenant total to an assigned-scope counsellor.
3. **Metric row:** Up to three cards: **Overdue follow-ups**, **Due today**, **New enquiries**. Each has a short scope/period caption and a link to the underlying filtered view. Sparse data shows 0 honestly; loading uses skeletons, failure shows a per-card error and retry.
4. **Main two-column region:** left, **Up next** follow-ups with lead, task, due label, owner, and completion action; right, **Recent enquiries** with contact name, interest, received time, source, and open action. On tablet stack these regions; mobile shows Up next first, recent enquiries below.
5. **Setup/status callout:** if the website is not published or a plan/usage threshold needs attention, show one relevant message with a direct route. Do not replace actual task cards with a product tour.

**States:** empty first-use dashboard says “No leads yet. Add a lead or share your website.” with the permitted action; no matching due work says “You’re caught up for now” and links to Upcoming/Leads. Loading skeleton labels regions; fetch failure does not overwrite existing visible cards with zeros. A 403/revoked membership state is handled by the shell, not an empty table.

## 3. Screen WS-02 — Leads list and detail

**List wireframe:** [Design Board, X3 — Workspace](UrmiNexus-Design-Board.html#x3); mobile adaptation: `board-workspace-mobile`.

### Leads list

- **Header:** “Leads,” count/subset (“My assigned leads” or “Workspace leads”), and **Add lead** if allowed. On mobile, **Add lead** may be directly below the header, not hidden behind the menu.
- **Search/filter row:** search by name or available contact; stage and owner filters; clear filters; result count. Inputs retain state in the route if appropriate; the visible subset and scope are clear. For a counsellor, owner filter must not expose the entire staff directory; it can be omitted or restricted to self/assigned options.
- **Table:** Name and contact, Stage, Owner, Next follow-up, Last activity, and a labelled **Open** link. Use text labels with badge icons for stage/due/overdue. The row's “Open” accessible name includes the lead name. Sorting is supported only if actually implemented.
- **Narrow layout:** stacked card with name, contact, stage, next follow-up (including Overdue or Due today), owner, and a full-width Open link. Keep search above the cards; filters appear in a labelled sheet.
- **Empty:** no records → “No leads yet” and Add lead if allowed. No matching filters → “No leads match these filters” and Clear filters. Denied scope → neutral permission explanation.
- **Error/loading:** retry preserves search/filter; loading skeleton does not flash the empty state. Pagination preserves query/filter and displays current range. An access change during a session displays that the scope changed, rather than silently returning records.

### Lead detail

**Primary action:** **Add follow-up**. **Secondary:** Edit lead, Add note (P1), Back to leads.

- **Header:** contact name, stage and owner in text, source and last updated. Action availability reflects role/assignment.
- **Summary region:** reachable contact methods, interest/qualification (approved fields only), current owner, next due follow-up, and source enquiry link when present.
- **Main column:** latest enquiry message, follow-up actions, internal notes if enabled, then chronological activity timeline. An original enquiry is preserved when converted; notes and timeline distinguish clearly.
- **Side column:** current stage/outcome, owner, created date, related enquiry. On mobile, current action first, then summary and tabs/sections for Timeline and Enquiry; avoid a narrow side column.
- **Follow-up dialog:** owner, due date/time and timezone, and note; primary **Set follow-up**; validate the date is explicit. Completion is an explicit separate action and records actor/time; reschedule and cancel explain their difference. No send-email claim.
- **Exceptions:** lead not found or access revoked → neutral unavailable state. Concurrent edits → show conflict with latest record and keep user's draft note, not overwrite. A failed completion preserves the dialog and does not remove the queue item.

## 4. Screen WS-03 — Enquiries inbox and conversion

**Primary action:** **Convert to lead** (or **Link to existing lead** where implemented). **Secondary:** mark read/assign.

- **Inbox list:** contact name, interest/message excerpt, received time, source site/page, read state, assignment state. New counts only include the visible scope. Empty inbox: “No enquiries yet” and, if allowed, “Open website” / “Add a lead”; if there are no permissions, do not show a button.
- **Detail:** preserve the original message and source site/page in a read-only block. Show submitted time, read state, and current linked lead. Assign/change assignment only from permitted options. Conversion explains that the enquiry will be linked to a lead and the original message remains available.
- **Conversion states:** in flight → label and prevent duplicate conversion; repeated request → one linked lead. If already converted, show the linked lead and **Open lead**, not another conversion CTA. Conflict in existing lead linking → show clear choice, do not silently overwrite or merge.
- **Assignment notification:** say “Assigned” when the assignment commits. Do not say “notified” unless a successful send occurred; if notifications are unavailable, show the assignment as the confirmed state only. Responsive inbox uses stacked enquiry cards with Open and unread text; filters in a sheet.

## 5. Screen WS-04 — Follow-ups

**Purpose:** execute due work. **Primary action:** open/complete the selected follow-up; optional **Add follow-up** from a lead.

- **Tabs or filters:** Due, Overdue, Upcoming. Text labels and counts use the selected workspace timezone; due times show local zone, with exact date/time. Due vs overdue is conveyed by words/icon and date, not only red. Tabs are real navigation/filter semantics; do not announce every count on auto-refresh.
- **Table:** Lead, follow-up note, Owner, Due, Status, and **Mark complete** / **Open**. A compact row action opens a focused completion confirmation when an outcome/stage change is needed. The user sees “Completed by you at [time]” after commit and the item leaves the due queue.
- **Responsive:** card layout with due/status first, note, lead, owner and a clearly labelled action. Sticky buttons must not cover text.
- **Empty/error:** “No follow-ups due right now” with Upcoming/Leads link; filtered empty state includes Clear filters; fetch error shows retry and preserves current view. Rescheduling leaves a history record; completion does not erase the original due time. An unauthorised or reassigned item explains access changed and does not save.

## 6. Screen WS-05 — Team and member management

**Blueprint:** `TEN-02` P0. **Primary action:** **Invite member** for Owner/Admin.

- **Members table/list:** name, email, role, status (Active/Invited/Suspended or approved wording), last activity only if actually available, and role/actions. Role changes explain the new scope. Invite email and role, with no implied auto-acceptance. Revoke unused invitation; deactivate/remove only with a clear consequence and confirmation naming the member and tenant.
- **Role help:** role label + short capability explanation. Admin cannot transfer ownership or close the tenant; the last owner cannot be removed. Disabled owner-only controls explain why. **Transfer ownership** is an explicit owner-only multi-step confirmation naming the recipient, resulting role, and consequences. On mobile, member card actions move into a labelled overflow menu; owner-only actions are visibly explained rather than hidden without context.
- **States:** no other members → explain a workspace can be operated by its owner and offer Invite member. Invitation pending is distinct from active. Sending error retains the entered email/role and is recoverable; success shows confirmed invitation state. A stale list or role conflict prompts refresh; no membership is silently changed.

## 7. Screen WS-06 — Workspace settings, plan, audit and export

Settings use a short sub-navigation for **Workspace**, **Plan & usage**, **Activity** (P1), and **Account**; keep roles/team in its primary workspace section. One settings column should not become a wall of fields.

- **Workspace:** editable display name, timezone, primary contact and address where relevant. Subdomain editing shows existing public address, availability state, and warning that changing it can break published links. Invalid/unavailable address rejects without partial rename. Show save confirmation only after commit. Logo/site branding stays in the website builder so staff aren't editing two sources of truth.
- **Plan & usage:** authoritative plan, limits, current period/end date, state and renewal/expiry explanation. Use specific labels and progress with textual numbers; “9 of 10 pages” plus explanation when close. A reached limit says what is blocked, what remains readable/exportable, and the remedy. Do not show an “Upgrade” CTA unless a real approved purchase/allocation route exists. Export is owner/authorised-role controlled, queued only when implemented as such, with accurate delivery state.
- **Activity (P1):** chronological redacted events with actor, action, object, time, and result; filters by event type/date only if implemented. No passwords, contact payloads, tokens, or full enquiry bodies. Empty history explains that it is empty; unavailable audit module is not replaced by fake events.
- **Account and closure:** account email, sign out; **Request workspace closure** is owner-only, behind a dedicated confirmation stating retention/export consequences from approved policy. No automatic delete claim before policy exists. An owner export path remains available within approved restrictions.
- **Tenant status banners:** a grace/read-only state names what is restricted and preserves the export route. Suspended/expired access is handled by a neutral server-returned state; the page should not expose records from another tenant or stale cache.
