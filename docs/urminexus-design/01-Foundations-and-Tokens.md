# 01 — Visual Direction, Foundations and Design Tokens

**Status:** proposed visual language for UrmiNexus. Values below are design inputs, not measurements of an existing product. Companion values: [UrmiNexus-Design-Tokens.json](UrmiNexus-Design-Tokens.json). Components: [02 — Components and Patterns](02-Components-and-Patterns.md).

## 1. Visual direction

**Calm, editorial operations software.** The shared platform pairs a deep mineral-ink navigation rail with warm off-white working surfaces, generous but disciplined spacing, and a restrained teal accent. Typography carries the hierarchy: confident large headings on marketing pages; smaller, closely spaced operational headings in the workspace. Thin borders and measured elevation clarify layers instead of surrounding every element with a heavy card.

- **Marketing:** open space, an asymmetric editorial hero, a clear primary CTA, and a composed product mock-up. No invented customer logos, testimonials, ratings, or outcome statistics.
- **Staff workspace:** a consistent high-information but calm shell. Metrics are subordinate to next actions; status and ownership are easy to scan; large data tables yield to concise cards on narrow screens.
- **Builder:** the working canvas is a site preview; controls are visually quieter than the result. Editing, saving, previewing, and publishing have distinct labels and status.
- **Public consultancy website:** high-confidence visual variety within an approved token system. The tenant's logo, colours, images, and content dominate. A small, consistent “Powered by UrmiNexus” attribution belongs in the footer where approved; it never replaces the tenant identity.
- **Platform admin:** shares the shared primitives but uses a different context bar and an unmistakable “UrmiNexus operator” scope marker. Avoid a colour cue alone for context.
- **Student portal (added proposal):** the consultancy's identity leads; the platform relationship is explicit. It uses simple, scannable status and update cards, not the staff sidebar or CRM jargon.

**Avoid:** neon gradients, stock illustrations of fake university rankings, generic dark purple dashboard styling, oversized pill-shaped primary controls everywhere, decorative data that implies operational truth, and typography that turns real labels into unreadable microcopy.

## 2. Typography

### Families and fallback policy

Use **Manrope** for display and interface headings and **Inter** for body, labels, and data. The intended self-hosted subset is Latin plus the needed punctuation. Use the system stack below as a fallback until the approved font assets are delivered. **Do not rely on a remote font request for first paint or privacy-sensitive public rendering.** Public templates choose only from approved, self-hosted display/body pairings; arbitrary font URLs and scripts are excluded.

```css
--font-display: "Manrope", "Segoe UI", Arial, sans-serif;
--font-body: "Inter", "Segoe UI", Arial, sans-serif;
--font-mono: ui-monospace, SFMono-Regular, Consolas, monospace;
```

### Type roles

The values are **CSS pixels at 100% browser zoom**. `rem` values use the default 16 px root. Do not disable zoom, set `user-scalable=no`, or clip text to fit. Use the role classes rather than ad hoc font-size values.

| Token | Size / line height | Weight, tracking | Use |
|---|---|---|---|
| `--type-display-xl` | `clamp(2.75rem, 5.7vw, 5.25rem)` / `1.02` | 650, `-0.045em` | Marketing hero only; short phrases, not body copy. |
| `--type-display-lg` | `clamp(2.2rem, 4.5vw, 4rem)` / `1.07` | 640, `-0.04em` | Public-site hero, public pricing hero. |
| `--type-display-md` | `clamp(1.8rem, 3vw, 2.7rem)` / `1.12` | 630, `-0.03em` | Public site section headline. |
| `--type-heading-xl` | `32px` / `1.18` | 650, `-0.025em` | Desktop staff page title; reduce to 28 px mobile. |
| `--type-heading-lg` | `24px` / `1.25` | 620, `-0.02em` | Onboarding step title, builder document title, admin section. |
| `--type-heading-md` | `18px` / `1.32` | 620, `-0.01em` | Card, modal, and panel heading. |
| `--type-heading-sm` | `16px` / `1.4` | 620, `0` | Compact group title. |
| `--type-body-lg` | `18px` / `1.65` | 400, `0` | Marketing lede, public body copy. |
| `--type-body-md` | `15px` / `1.55` | 400, `0` | Staff body and default controls; 14–15 px. |
| `--type-body-sm` | `13px` / `1.5` | 400, `0` | Supporting detail and dense tables. |
| `--type-label-md` | `14px` / `1.35` | 570, `0` | Form labels and button labels. |
| `--type-label-sm` | `12px` / `1.4` | 620, `0.02em` | Compact navigation group labels; never sole error or status cue. |
| `--type-caption` | `12px` / `1.5` | 450, `0` | Metadata, helper copy. |
| `--type-overline` | `11px` / `1.4` | 680, `0.09em`; uppercase | Short eyebrow, sparingly. |

Use one `h1` per view. Modals have a labelled heading at the right hierarchy level; do not suppress heading semantics to get a style. Buttons, navigation, field values, and public text are at least 16 px where mobile browser zoom would otherwise interfere with input. Never use `outline: none` without a visible replacement.

## 3. Colour system

The palette uses explicit semantic **roles**, not component-specific hex values. The status colours below target the following contrast pairs: text at least 4.5:1 on its matching light surface, with control borders at least 3:1 where they are the only visible boundary. Measure pairs in the rendered design and during future implementation; do not assume colour names certify contrast. The visual board's decorative sample chips are not exhaustive contrast tests; focus states and all real component pairings still require measurement.

| Role token | Light value | Intended use / pair |
|---|---|---|
| `--canvas` | `#F6F5F0` | Warm neutral main background; ink text. |
| `--surface` | `#FFFFFF` | Cards, forms, modal, preview page; ink text. |
| `--surface-subtle` | `#EEF2EF` | Selected quiet group, table head, helper panels; ink text. |
| `--surface-inverse` | `#16343C` | Dark brand rail, marketing closing section, inverse text. |
| `--text-primary` | `#193039` | Main titles and copy on light roles. |
| `--text-secondary` | `#53666C` | Supporting copy on white and canvas. |
| `--text-inverse` | `#F7FBFA` | On dark ink/brand; checked pairs only. |
| `--text-disabled` | `#7A888D` | Disabled label only, paired with a disabled surface and non-interactive semantics. |
| `--border` | `#CBD7D4` | Inputs and explicit containers; subtle dividers can use a lighter derived alpha only when not the sole control boundary. |
| `--border-subtle` | `#E2E9E5` | Decorative separators, row divisions. |
| `--brand` | `#0B6B67` | Primary action, selected text links, key brand marks. |
| `--brand-hover` | `#075450` | Hover/pressed action. |
| `--brand-soft` | `#E1F1EE` | Quiet selected navigation, brand-neutral callout. |
| `--brand-strong` | `#10424A` | Inverse/strong brand surfaces. |
| `--accent` | `#D6A56F` | Editorial highlight, visual rule, chart secondary series. Not primary text or button background. |
| `--focus` | `#AD4A0B` | Strong visible keyboard focus ring on light and dark backgrounds, with a contrasting outer halo if needed. |
| `--info-text` / `--info-soft` | `#245B92` / `#EAF2FB` | Information text and banner/card surface. |
| `--success-text` / `--success-soft` | `#17634F` / `#E4F3EC` | Confirmed state and matching surface. |
| `--warning-text` / `--warning-soft` | `#785213` / `#FCF1D8` | Attention, grace/limit warning and matching surface. |
| `--danger-text` / `--danger-soft` | `#9A3133` / `#FBECEC` | Destructive confirmation and field error text. |
| `--danger-solid` / `--on-danger` | `#A03536` / `#FFFFFF` | Confirm irreversible action only; icon and wording also identify it. |
| `--overlay` | `rgb(12 29 35 / 0.52)` | Modal backdrop. |

Every status component pairs a **symbol, text label, and colour**. Do not use a red dot without text. The accent is not used for error, success, or primary-action meaning. Do not rely on hue alone to distinguish linked buttons, stage names, or graph series. On the public site, the tenant's brand colours replace **only declared brand tokens**; system warning/error/focus tokens retain enough contrast to remain usable. Colour edits are validated with contrast and a clear warning before publication.

## 4. Spacing, radius, elevation and layering

- **Spacing:** use a 4 px base. Primary rhythm `4, 8, 12, 16, 24, 32, 48, 64, 96` px. Use 16 px as the default card inner gap, 24 px for standard desktop section padding, and 32–48 px between significant page groups. On mobile use 16 px page gutters and 24 px section gaps; do not squeeze a table into the gutter.
- **Radii:** `4px` for tags and compact marks, `8px` for inputs and buttons, `12px` for cards, `16px` for dialogs, `24px` for a large public image/feature panel. Avoid capsule shapes except small status chips or explicitly icon-only circular controls.
- **Elevation:** a base surface uses border only; elevated popovers `0 4px 14px rgb(16 43 50 / .10)`; dialogs `0 16px 48px rgb(16 43 50 / .20)`. Do not give every section a shadow. Borders remain visible under forced-colours/high-contrast modes.
- **Z-index:** base content 0; sticky builder/toolbar 20; site header 30; dropdown/popover 40; mobile drawer 50; modal overlay 60; modal 70; toast 80. Do not stack two modal layers: a confirmation replaces the parent decision surface. A toast never blocks critical recovery or has to be the only place an error appears.

## 5. Grid and responsive behaviour

Use a **mobile-first, content-led layout**. The widths below are reference test widths, not a promise of support for every possible intermediate device.

| Breakpoint | Reference width | Page gutter | Columns / gap | Shell behaviour |
|---|---:|---:|---|---|
| `sm` mobile | 360 px | 16 px | 4 columns, 16 px gap | One-column content. Drawer nav. Actions wrap or stack. Preview tabs separate edit from view. |
| `md` tablet | 768 px | 24 px | 8 columns, 20 px gap | Narrow icon rail or collapsible sidebar. Two-column cards allowed; forms may be two columns only where the task remains easy to scan. |
| `lg` desktop | 1024 px | 32 px | 12 columns, 24 px gap | 240 px staff sidebar appears if space supports it. Builder preview is a resizable pane. |
| `xl` wide | 1440 px | 48 px max content gutters, with a sensible max-width | 12 columns, 24 px gap; marketing content around 1240 px | Comfortable wide layouts, not stretched full-bleed forms or tables. |
| Builder breakpoints | 360 / 768 / 1440 | Site preview is scaled to fit its pane | Simulated public pages keep their own gutters | Preview device selector communicates whether the public output is in mobile, tablet, or desktop mode. |

**Containers:** staff content maximum `1440px` including padding; forms/reading columns `560–720px`; marketing grid maximum `1240px`; public long-form copy generally `65–75ch`. Tables with many columns may scroll **inside a labelled focusable region** on desktop and narrow viewports; prioritise identity, next action, and status columns. At mobile, replace with stacked records with an “Open lead” affordance and explicit header labels. Do not hide essential data behind hover or rely on swipe gestures for destructive actions.

**Touch:** a minimum target of 44 × 44 CSS px (WCAG 2.2 AA target-size minimum is 24 px; use the larger product target as default). Keep 8 px separation between neighbouring targets. For dense desktop tables, row actions remain keyboard accessible and touch-safe.

**Text and zoom:** reflow at 320 CSS px and 400% zoom for standard text where applicable; avoid fixed heights that clip translated or zoomed text. Set min-height on controls rather than a single hard height where multiline is possible. A horizontal preview may scale visually while its real template is verified at the intended viewport.

## 6. Motion, content and accessibility requirements

### Motion and loading

- **Motion and reduced preferences.** Use 120 ms hover/focus feedback, 180 ms popovers/small state changes, and 240 ms drawers/modals. Do not animate layout continuously, scrolling, or publish state for decoration. Respect `prefers-reduced-motion: reduce`; replace transitions with immediate states and avoid motion that hides progress. Loading skeleton surfaces are labelled as busy only on the affected region; avoid constant screen-reader announcements for every shimmer. Keyboard focus rings stay immediate even if other motion is reduced.

### Accessibility baseline

- Follow WCAG 2.2 AA as the public-template target and an applicable practice for core staff workflows. Plan semantic headings and landmarks, descriptive page titles, skip links, consistent navigation, labelled controls, visible focus, keyboard access, accessible names, error identification, recovery suggestions, and status announcements.
- All input errors appear next to the field, use a text message, and set an accessible description; summary errors link to the affected field when the form is long. Required fields have a persistent text or programmatic requirement, not only an asterisk.
- Do not mark inactive controls as clickable. Native disabled buttons cannot be focused; when the reason is essential to the task, keep a visible explanation and a way to resolve it. Reserve `aria-disabled` for controls that must remain focusable in a specific pattern.
- Use `aria-live="polite"` for save/publish completion, `role="alert"` sparingly for urgent blocking errors. Do not announce every keystroke or repeat a toast and an alert for the same event.
- Dialogs: labelled title, described consequence, focus starts at the title or least destructive choice, Escape closes unless an irreversible operation is in flight, focus restores to opener; background content is inert. Do not use modal dialogs for passive tips, filters, or every edit.
- Drag-and-drop reordering in the builder always has keyboard-accessible **Move up / Move down** controls. Long forms are in sections, not an unusable single column with a 40-field wall.
- Target and contrast checks apply to public images/text and third-party-like tenant content too. Tenant-entered text can exceed the template's accessibility assumptions; the builder provides guidance and publishing checks, not a false guarantee.
- Accessibility statements and a supported contact/reporting route need owner review before public launch. No regulatory certification is claimed.

### Content design

Write direct, task-led labels: **Create workspace**, **Save draft**, **Publish website**, **Mark follow-up complete**. Use “website” in tenant-facing UI, not “snapshot” or “live pointer.” Explain consequences before asking: “This removes the page from the next published website. The saved draft is not deleted.” Name specific constraints in limits (“10 pages in this plan; delete a page or contact support”); do not display a generic “quota exceeded.” All example names, dates, prices, and metrics in the wireframes are placeholders, not live data.
