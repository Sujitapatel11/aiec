# 06 — No-Code Website Builder

**Experience:** X4 · **Audience:** Owner, Admin, and explicitly permitted content editors · **Blueprint:** `WBL-01`–`WBL-08` (P0); hostname connection `PUB-05` (P1).

The builder is a **schema-driven, section-based editor**, not a free-form canvas or arbitrary HTML editor. It always makes three states easy to distinguish: the saved draft being edited, the protected preview, and what is live publicly. Publishing is an explicit, validated action.

## 1. Sitemap and persistent state

```text
Website overview (draft status / live status / primary action)
├── Pages and navigation
├── Editor ──> Sections / Content / Design / Preview
├── Templates ──> choose template ──> confirm effect on draft
├── History ──> saved revisions / live snapshots ──> rollback confirmation
├── Hostnames / domains ──> platform address / custom-domain setup (P1)
└── Publication checks ──> Publish confirmation ──> publication result
```

### Builder top bar and responsive shells

- **Top bar:** workspace context, page name, save state, Preview, and primary **Publish website** or **Publish changes** when available. A live badge says **Live** only when a published snapshot exists; it does not mean the current draft is live. A separate **View live site** link is secondary.
- **Desktop (1024 px and above, reference 1440):** section/page navigator ~240 px, selected-section editor ~360 px, preview fills the remaining available area. The three panes have clear labels. The preview is the result, not another decorative dashboard card.
- **Tablet (768 px):** a narrow navigator or mode selector, with the editor and preview displayed in separate modes or stacked on sufficiently wide screens. No tiny three-column squeeze. A bottom/side control switches **Edit** and **Preview**, keeping selected page/section.
- **Mobile (360 px):** one task at a time. A top bar with **Back**, page name, save state, and overflow actions. Page/section lists are full-screen panels; section editing is a single column; Preview is a labelled mode that shows the responsive public rendering, not the staff form. Publish/Preview are reachable in the top-level action sheet. Drag is optional; **Move up** and **Move down** are always available.

### Save states and recovery

| State | Visible response and behaviour |
|---|---|
| **Saved** | “Saved · [time]” if reliable; changing a field sets **Unsaved changes**. No continuous “saved” claim while a request is pending. |
| **Saving** | Text indicator and restrained progress; don't block typing unnecessarily if the approved save queue can safely coalesce edits. Do not present success until the server confirms. |
| **Save failed** | Inline persistent banner with Retry; the entered text and section selection remain. Do not close the page or replace the preview with a full-page error. |
| **Conflict** | “This draft changed elsewhere. Your unsaved edits have not been saved.” Offer **Load latest draft** (with confirmation) and, where feasible, **Compare / copy my changes**. Never silently pick the newest response. |
| **Leave unsaved** | On navigation or close with unsaved input, a confirmation names the page and options: Stay, Save and continue if safe, Discard changes. Use browser before-unload behavior where supported as a backstop, not the only protection. |

## 2. Screen WBL-01 — Website overview and templates

**Overview wireframe:** [Design Board, X4 — Website builder](UrmiNexus-Design-Board.html#x4). **Primary actions:** **Edit draft** and, when valid and permitted, **Publish website**.

- **Overview:** status panel with **Draft not published** or **Draft differs from live** and a real live URL. Next actions: Pages, Edit draft, Preview, Publish. A first-use explanation says the starter draft is editable and visitors cannot see it until publication. Do not use a big analytics chart or fabricated traffic numbers.
- **Template gallery:** three complete choices with clear names and short intended use: Professional consultancy, University-partnership, Compact advisory. Each preview is a labelled thumbnail or miniature home page; open a full-width template preview rather than relying on thumbnails alone.
- **Applying a template:** a focused confirmation explains which draft pages/sections will be replaced, and whether the current live website changes (it must not). Provide Cancel and **Apply to draft**. Existing draft content that would be overwritten requires an explicit acknowledgement; no silent replacement. On failure, keep the prior saved draft and live site intact.
- **States:** loading uses gallery skeletons; a template unavailable for the tenant plan shows the exact limit; missing template media uses a deliberate placeholder with an explanatory caption and not a broken image icon. No-match filtering → Clear filter; no editable site → permission/status explanation.
- **Asset controls:** upload logo (PNG, JPEG, WebP; proposed 2 MB limit) and favicon (PNG or ICO; proposed 512 KB limit). Native file chooser with a visible file name, size, replacement and removal; accepted types and limits are helper copy, not only an error after upload. Invalid/oversize/malformed files show a field error; valid draft uploads show a preview and remain private until included in a public snapshot. Removing a logo leaves a legible tenant wordmark. Replacing never mutates an old published asset.

## 3. Screen WBL-02 — Page editor and section composition

**Wireframe:** [Design Board, X4 — Website builder](UrmiNexus-Design-Board.html#x4), with mobile adaptation shown in the board.

### Regions and content hierarchy

1. **Page selector and navigator:** Pages list with the current page marked; each page row offers Rename, Duplicate, Hide/Show, Delete and Set as home according to the approved capabilities. Rename of a path warns about public link effects; no redirect claim before `PUB-04`. Linked-page deletion warns what will be lost and what remains in the draft/history.
2. **Section stack:** ordered list of section instances, with type-specific label and status such as **Hero**, **Programmes**, **FAQ**, **Enquiry form**. Selected row opens its settings. Actions include **Add section**, **Move up**, **Move down**, **Hide** and **Delete**. Hiding preserves content and shows it in the draft only as hidden. Deletion asks confirmation and is distinct from hiding. Keyboard operation is always present.
3. **Selected-section form:** one schema form at a time. For example, a programme-cards section contains heading, optional supporting text, bounded list of cards (title, description, optional image/link) and declared layout choice. Required fields are visible. Editing changes the draft only. Unknown/malformed section state is reported with the affected section, never a raw stack trace.
4. **Preview:** renders the current selected page in a desktop, tablet or mobile viewport selector. The preview uses the same declared content/theme settings as publication; it is not a second visual approximation. A **Preview website** action opens the protected full view with a persistent label **Draft preview · not public**, without changing public state. If a preview is loading or unavailable, use an explicit status and retry rather than an old screenshot passed off as current.

### Initial section catalogue

| Section type | Required/optional content | Layout / fallback |
|---|---|---|
| Hero | Headline required; optional support text, image, primary CTA | Image optional → text-led layout or approved placeholder; no broken media. |
| Rich text / heading | Heading or approved safe text body | Bounded rich text subset; fallback empty section validation warning. |
| Programme cards | Section heading; repeatable title + description; optional image/link | One column mobile; up to approved card count; empty list can’t publish as a complete block unless explicitly allowed. |
| Feature list | Heading and short items | Readable stacked or multi-column list, never tiny tiles. |
| Testimonial | Quote and attributed name; optional role | Unapproved or absent image → initials/plain quote. Do not fabricate a real person or proof. |
| Image with text | Text and optional image/CTA; layout variant | Intentional image placeholder; mobile stack with text order preserved. |
| Team | Name and optional role/photo | Initials fallback; no real AIEC people are presumed. |
| FAQ | Question + answer pairs | Accessible disclosure buttons; visible keyboard focus; no content hidden by hover. |
| Call to action | Short heading and optional approved action | Clear text contrast; avoid empty link. |
| Enquiry form | Enabled/required fields, labels and approved consent text | Disabled state is not writable; no file upload or arbitrary field expressions in MVP. |

**Validation and states:** Add section opens an accessible picker grouped by purpose. Empty pages can be edited but cannot be published as a complete site if schema requires content. Publish check reports page + section + field, e.g. **“Home › Programmes › card 2: add a title.”** Fix links select the field. A loading state never blocks the rest of the editor. Duplicate-name/path validation is local and server-confirmed. A save conflict retains changes; undo only if implemented with reliable history and labelled.

## 4. Screen WBL-03 — Theme and brand controls

**Wireframe:** [Design Board, X4 — Website builder](UrmiNexus-Design-Board.html#x4) includes a compact design panel. **Actions:** apply to draft; reset with confirmation.

- **Groups:** Brand identity (logo/favicon), Colours (brand, secondary, background, text; declared surfaces), Typography (approved font pair, heading/body scale within bounds), Density (comfortable/compact as approved), Button and link styles. Use labelled inputs or a colour control with a text/hex field where supported; do not rely only on a tiny colour wheel.
- **Preview coupling:** choosing a colour updates the preview and contrast status. A problematic pair shows “Text contrast is too low for this combination” beside the field and in the publish check. The editor may allow draft experimentation, but cannot publish an invalid/unreadable combination when the registry policy requires a pass. Do not disable all editing after a temporary invalid entry.
- **Reset:** confirm **Reset theme to template defaults**. It affects theme values, not page copy or live publication; cancellation leaves all values unchanged. Reset result has a separate state and can itself be saved to the draft.
- **Limits:** no arbitrary CSS, HTML scripts, remote embeds or unsupported font URLs. If an approved colour/font is unavailable, the control is absent or disabled with a reason. Contrast plus focus indicator checks also include buttons, links and inverse surfaces. Theme scope never leaks into UrmiNexus staff chrome.

## 5. Screen WBL-04 — Preview, history, publish, and rollback

### Preview and history

- **Preview:** protected view with clear **Preview · draft not public** label and a way back to editor. Check page, viewport mode and latest acknowledged save. A preview access failure is neutral, not a page that leaks content. Preview never mutates live output and is excluded from public indexing.
- **History:** saved revisions and published snapshots are distinct lists or clearly separated sections. Each row has date/time, page/site scope, actor if available, and status. **Restore as draft** for a saved revision creates a new draft with confirmation; it never directly publishes. **Rollback live website** applies to a previously published snapshot and names its time/version. Rollback confirmation explains live vs draft; on success show current live version and audit consequence, not a fabricated instant cache update before confirmed.
- **History state:** no snapshots → explain that publishing creates one. Loading uses labelled skeleton. Failure keeps current draft; no selection silently applied. List pagination preserves selection context.

### Publication check and result

**Primary action:** **Publish website** (first time) or **Publish changes**. If unavailable: say “Only an authorised editor can publish” or the named plan/status constraint. Do not leave a dead button as the only explanation.

1. **Preflight:** summarize site/pages/sections checked, errors requiring attention, and non-blocking warnings. If invalid, list affected page/section/field and offer **Go to issue**. The old live website remains available and is named. There is no fake “Published with errors” success.
2. **Confirmation:** names the workspace and site, states that visitors will see this draft when publishing succeeds, and keeps Cancel. For replacement of an existing live site, state which version will replace what. Publishing should be an explicit action, not an implicit side-effect of Save.
3. **Pending:** close confirmation or keep a progress surface labelled **Publishing website…**; prevent duplicate publish action. If connectivity fails, recheck the authoritative status before offering another attempt. A safe retry never duplicates history or creates a mixed page set.
4. **Success:** “Your website is live” or “Changes are live,” with actual public URL and **View live site**; include last published time when reliable. A success response must mean the snapshot was stored and the live pointer updated. Cache propagation may still be in progress; use truthful wording if verification is pending.
5. **Rollback / unpublish:** choose a prior published snapshot or use **Unpublish website**. Confirmations name the public effect; unpublish leaves saved draft and rollback history intact. The result includes the last live version if rollback and an audit actor. A failed rollback leaves the currently live version explicit.

## 6. Screen WBL-05 — Hostnames and domains (P1)

**Default:** platform subdomain is live and tested. Custom-domain entry is visible only if the tenant is entitled and the approved host capability is available; otherwise show a factual note and the working platform address. Do not show a payment control or pretend custom domains are included free.

- **Enter hostname:** normalise and explain duplicate-claim/pending states. Show the precise DNS record and certificate readiness separately as **Pending DNS**, **Certificate pending**, **Active**, or **Action needed** with plain text and symbols.
- **Actions:** Check status / copy DNS values; Recheck only where it triggers a legitimate verification, not an unsafe repeated submission. **Active** includes HTTPS test link. Removal is confirmation-gated and disables mapping without deleting the site. Errors explain provider/DNS delay without blaming the user when evidence is absent.
- **Responsive:** technical values use a copyable monospace block that wraps or scrolls locally without page overflow. On mobile stack statuses and steps in reading order. Never show a provisional mapping as active.
