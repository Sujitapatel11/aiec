# 02 — Reusable Components and Interaction Patterns

**Status:** proposed component contract and visual anatomy. This is not code, a package, or a claim of existing component coverage. Values resolve to [Foundations and Tokens](01-Foundations-and-Tokens.md).

## 1. Naming and ownership

Use one stable name per component role and consistent modifiers across the seven experiences. A brand token changes appearance, not meaning or permissions.

| Family | Pattern | Role | Examples |
|---|---|---|---|
| Foundation | `un-{role}` | Design tokens | `un-color-brand`, `un-space-16`, `un-focus-ring` |
| Visual primitive | `Un{Purpose}` | Shared, stateless presentation | `UnButton`, `UnBadge`, `UnField`, `UnCard`, `UnTable` |
| Composition | `{Context}{Purpose}` | Composed for a task; not a generic “mega” component | `CrmFollowUpQueue`, `SiteThemePanel`, `OperatorTenantSummary`, `StudentUpdateCard` |
| Page pattern | `{Experience}{Screen}` | Screen-level layout and composition | `BuilderPageEditor`, `OnboardingWorkspaceStep`, `PublicEnquiryPage` |

Variant and state names use kebab-case: `variant="primary"`, `size="sm"`, `tone="danger"`, `state="error"`. Slot names describe purpose: `leading`, `body`, `supporting`, `actions`. Do not name a token for a page or a component for a one-off colour. The common prefix `Un` is reserved for shared visual primitives, not a framework import or any implementation namespace. Context components may import shared primitives; the public renderer consumes only the safe published component registry. Staff-only modal or editing primitives must not enter that registry.

### Component registry

| Component | Variants / key inputs | Interaction and content |
|---|---|---|
| `UnButton` | Primary, secondary, quiet/tertiary, danger; default/compact; icon-leading/trailing; icon-only; loading | Verb-first label. One primary action per task region. Icon-only requires an accessible name and tooltip. |
| `UnIcon` | Decorative vs meaningful | Decorative hidden from assistive tech; meaningful controls have text or a name. No icon is the only status cue. |
| `UnField` | Text, email, phone, password, textarea, select, combobox, checkbox, radio group, date/time | Persistent visible label, optional helper, required cue, error below field, optional prefix/suffix. A small helper never replaces the label. |
| `UnFilePicker` | Logo, favicon, import CSV | Native file picker styled without hiding its accessible input. State accepted types and limits, show file size and progress, preserve form on failure. |
| `UnSearch` | Inline filter / command-style page search | Label or icon with accessible name; clear control; result count and empty result text. Debounce, cancel stale results, keep query in URL only where the route permits. |
| `UnBadge` | Neutral, info, success, warning, danger; small pill | Text plus optional symbol. “Due,” “Overdue,” “Draft,” “Live,” “Pending DNS” must be text. |
| `UnCard` | Default, selected, interactive link, summary metric, callout | Heading, supporting content, and optional action. A clickable card never contains a second nested clickable area; put the action in a link or use a distinct action row. |
| `UnTable` | Standard, compact, selectable | Caption/heading, explicit columns, sortable header with state, pagination and result count. Row actions have context in their accessible name. |
| `UnDialog` | Information, form, confirmation | Title, body, actions; Escape and focus return; destructive wording and labelled consequence. |
| `UnDrawer` / `UnSheet` | Navigation, filters, mobile editing | Focus-managed off-canvas surface; close by button/Escape; unsaved-change guard applies to editor changes. |
| `UnTabs` | Horizontal, mobile scroll-contained | Real tab semantics only when panels switch in place. Separate routes for major pages. Selected state not colour-only. |
| `UnAlert` | Info, success, warning, error; inline/banner | Title, explanation, recovery action; important error not toast-only. Dismissible only when safe. |
| `UnProgress` | Determinate/indeterminate, onboarding, upload | Label the operation and keep progress near the affected region. No invented percentage for unknown time. |
| `UnEmptyState` | First use / no results / denied | Brief title, specific explanation, primary recovery or next action; illustration optional. |
| `UnMenu` | Account, row actions, workspace switcher | Keyboard button/menu pattern; current item is announced; destructive row action separated. |
| `UnAvatar` | Initials, image, compact | Fallback initials; not identity proof or the sole person label. |
| `UnToast` | Neutral / success / error notice | Short confirmation that does not require a decision; do not replace inline error. Avoid auto-dismiss for actions that need recovery. |
| `UnPagination` | Numbered or previous/next, result count | Preserve filters, announce new page focus or result count; no phantom next page. |
| `UnStepper` | Linear onboarding, steps with completion | Text names and current/completed/locked state; completed steps may be revisited only if safe. Not a progress bar alone. |
| `UnCodeSnippet` | DNS record/copyable technical value | Monospace, selectable, copy confirmation; never put secrets in a non-secret snippet. |
| `UnSplitView` | Desktop builder navigation/editor/preview | Regions have labels; keyboard order follows navigation → editing → preview; narrow layouts use modes, not tiny side panes. |

## 2. Core controls: buttons, inputs and cards

### `UnButton`

- **Primary:** brand fill, inverse label, 40–44 px min height, 16 px horizontal padding; `brand-hover` on hover/pressed. Used for **Create workspace**, **Save draft**, **Publish website**, **Submit enquiry**.
- **Secondary:** surface fill with a visible neutral border, primary text; secondary actions such as **Preview**, **Cancel**.
- **Quiet/tertiary:** text/link styling for low-emphasis tasks, with visible hover and focus. Do not use it for the only available path to recover from an error.
- **Danger:** outline/danger-text for the entry point where feasible, solid `danger-solid` only for the final irreversible confirm. Label the action (“Unpublish website”) rather than “OK”.
- **Loading:** keeps its width or reserves the label, shows a spinner with an accessible busy state, and prevents duplicate mutation. Text can be “Saving draft…” with `aria-busy`; do not display success before confirmation. If no timeout is defined, allow a recoverable retry state, not a permanently spinning button.
- **Disabled:** muted but readable, no hover/pressed animation; paired reason in surrounding text or an accessible hint. Where the task requires exploration of an unavailable action, retain focusable context and a recovery link. Disabled styling alone never substitutes for a server permission/entitlement check.
- **Focus:** clear ring with at least 3 px outline and a 2 px offset; ensure ring is visible on adjacent surfaces and in forced colours. Do not rely on the cursor pointer as feedback.

### `UnField`

Anatomy top-to-bottom: **label → optional short helper → control → error or validation hint**. The label stays visible; do not replace it with placeholder text. The default control is a 44 px min-height surface with a 1 px `border`, 8 px radius and comfortable horizontal padding. Focus uses the same ring as buttons. A disabled input is non-editable and visibly disabled; an error field has danger border, icon, a concise message, and an accessible description. Success is not indicated by turning every field green.

Validate on blur/submit for ordinary inputs and not on every keystroke. On correction, clear stale errors after a subsequent relevant check. A server response that changes a field must not erase valid user input. Show constraints up front (size, type, date/time zone); errors state what is wrong and how to fix it. Password fields have show/hide with an accessible name; never copy a password into a URL or log. Checkboxes with consent are not pre-checked where consent must be active. Date/time controls show the timezone (for example, **Asia/Kolkata**) and use an unambiguous text preview if native controls vary.

### `UnCard`

Use a 12 px radius, 1 px `border-subtle`, white surface, 16–24 px padding. The heading leads; supporting copy is not disguised as a link. Metric cards name what is counted and the applicable period/scope; an unavailable metric shows “Not available” with reason rather than a fake zero. A card with a single action may use a whole-card link; if there are multiple actions, use a standard card with separate labelled buttons. Selected/active cards use a border plus a text or check indicator.

## 3. Tables, dialogs and navigation

### `UnTable`

- **Desktop:** header labels, optional sorting indicator and direction, row selection only if a bulk action is present. Lead row: name and contact in first column; stage, owner, next follow-up and last activity in clear columns. Actions pinned at the end, not hidden behind hover. Plan limits and warnings appear in their context, not as an unexplained badge.
- **Table scope:** every result list says what subset it displays, e.g. **“My assigned leads”**, and shows the current filter/search and result count. A counsellor sees only permitted records; a viewer has no edit action. Client-side hiding is not the control.
- **Loading:** show stable column and row skeletons with a short text status (“Loading leads…”); never show “No leads” before the fetch resolves. Error preserves filters and provides retry. An empty result for a search has a **Clear filters** action; an empty first-use list has **Add lead** if permitted.
- **Mobile:** switch to stacked record cards or an accessible key–value list; keep the primary record link and the essential next action visible. Use a labelled scrollable table only where comparison genuinely requires columns. Avoid fixed-width table overflow on the document body. Pagination remains reachable after the list, with a concise current range.

### `UnDialog`

- **Information/form:** short task, 1–2 columns within 560 px max for a form, persistent actions. Use for a focused edit or create task that cannot be completed well inline; do not wrap every detail view in a modal.
- **Destructive confirmation:** title names the object and consequence; a summary states what changes and what is preserved. **Cancel** is the default safe focus, while the destructive action is explicitly labelled. Type-to-confirm is reserved for high-impact closure/deletion; routine unpublish uses a clear, named confirmation without gratuitous friction. Disable confirm only when prerequisites are unresolved, with the reason visible.
- **In-flight:** prevent duplicate submit. Escape closes only when safe; if a request has started, display pending state rather than implying it was cancelled. Failure remains in the dialog with recovery. On completion, close and restore focus to the relevant opener; announce the outcome via status.

### Navigation, tabs, menus, alerts

- Use the appropriate control for the job: a navigation list for pages, **tabs only** for adjacent content in the same context, and a menu for a short set of commands. Do not implement a dropdown with a `<div>` that lacks keyboard focus semantics.
- Workspace switcher opens with the current workspace first and labelled **Current workspace**; all other memberships are explicitly selectable. An empty state explains when no other verified memberships are available. Switching is a server-validated navigation, not a decorative client filter.
- A warning banner is specific and persistent until its cause changes or an authorised user dismisses it where safe. “Read-only during grace” appears next to the affected action; its export path stays easy to find.
- Toast duration is long enough to read and dismiss; it never replaces an inline error or is the sole notice of a destructive failure.

## 4. Shared states and asynchronous patterns

| State | Shared visual / content rule | Representative use |
|---|---|---|
| **Loading** | Show only the affected region; stable skeleton or progress text, no fake data. Disable duplicate submit with a labelled in-flight state. | Lead table, plan summary, preview frame, publish job. |
| **Empty** | Explain why the list is empty and what to do; different copy for first use and no search results. | No leads; no template match; no student updates. |
| **Error** | Inline error identifies what failed, whether the user's input is preserved, and a retry/recovery action. Avoid exposing raw errors. | Lead fetch, invalid form, failed save, publish validation. |
| **Success** | Appears after confirmed mutation; concise and attributable. Include next step when useful. | “Workspace created,” “Draft saved,” “Follow-up completed,” “Website published.” |
| **Disabled** | Visually quieter, no interaction; include a visible explanation and remediation where relevant. Never rely on opacity alone. | No publish permission; limit reached; DNS still pending. |
| **Partial / conflict** | Show the affected object and keep other work safe. A conflict offers reload/compare/keep working, not silent overwrite. | Two-tab draft conflict; CSV partly invalid; publish one invalid section. |

### Async task contract

1. **Idempotency.** A click produces one intended mutation. Retries use the same operation identity where required. The UI shows “Publishing…” until a result is known; a refresh during an in-flight task must not present duplicate confirmations.
2. **Read versus mutation.** Loading the page does not itself convert an enquiry, publish a site, or mark an item read. Explicit user actions are separate and announce the result.
3. **Save and conflict.** The builder displays **Saved**, **Saving…**, **Unsaved changes**, or **Save failed** with the last confirmed time where available. Conflict copy: “This draft changed elsewhere. Your unsaved edits have not been saved.” Offer **Load latest draft** (with confirmation) and, where feasible, **Compare / copy my changes**. Never silently discard either version. Before offering a save retry after a lost response, reconcile with the authoritative draft so a delayed first save cannot silently overwrite it.
4. **Permissions changing mid-session.** If the server denies a previously displayed action, explain that access changed and do not pretend the save succeeded. Keep user-entered unsaved content available for safe copy/export if policy permits, without exposing newly restricted records.
5. **Entitlements.** The server returns a specific constraint and the UI names it, the current use and the available remedy. Existing data stays visible/exportable according to policy; “upgrade” appears only if a valid purchase or allocation route actually exists.
6. **Public submission.** Prevent duplicate button clicks without trapping a genuine retry. Failure retains valid field input and explains how to retry; success states “We received your enquiry” only after durable storage. Rate limits are not “Sent.” The public confirmation must not claim a staff member already contacted the visitor.
