# 11 — Screen Register and Wireframe Index

**Design version:** 1.0. All rows are proposed screens. Wireframe labels in the **Wireframe or supporting layout** column correspond to the panel locator in the following table. `P-EXT` is the proposed student portal extension, not part of the blueprint's P0/P1/P2 counts. The [Experience Map](00-Experience-Map.md) and [Foundations](01-Foundations-and-Tokens.md) define common navigation and responsive rules.

**Wireframe locator:** the first four targets are anchors in `UrmiNexus-Design-Board.html`. The other locators identify the relevant labelled section of that board. Only the linked anchors are navigation targets; the locator names are index labels.

## 1. Wireframe locator

| Locator in the screen table | Where to look |
|---|---|
| `board-marketing-home` | [X1 — Marketing](UrmiNexus-Design-Board.html#x1), including desktop, tablet and mobile rules. |
| `board-onboarding` | [X2 — Account and onboarding](UrmiNexus-Design-Board.html#x2), including narrow auth and workspace steps. |
| `board-workspace` / `board-workspace-mobile` | [X3 — Workspace](UrmiNexus-Design-Board.html#x3), desktop lead workspace and mobile/tablet comparison. |
| `board-builder` | [X4 — Website builder](UrmiNexus-Design-Board.html#x4), desktop three-pane editor and phone mode example. |
| `board-public-site` | [X5 — Public consultancy websites](UrmiNexus-Design-Board.html#x5), two themes, mobile views, enquiry and confirmation. |
| `board-public-states` | The **Public unavailable / unpublished host state** and **Branded 404** samples in the board's States section. |
| `board-admin` | [X6 — Platform admin](UrmiNexus-Design-Board.html#x6), directory and metadata summary. |
| `board-student` | [X7 — Student portal](UrmiNexus-Design-Board.html#x7), desktop home, phone home and sign-in guidance. |

## 2. Screen specifications

| Screen ID | Surface | Screen / pattern | Primary action and regions | Blueprint / status | Wireframe or supporting layout |
|---|---|---|---|---|---|
| MKT-01 | Marketing | Platform home | **Create account**; short public header, editorial hero, product workflow, scope note, closing CTA/footer | MKT-01 · P1 | `board-marketing-home`; desktop, tablet, mobile |
| MKT-02 | Marketing | Plans and policies | Read current plan or return to sign-up; catalog/policy copy with approved unavailable state | MKT-02 · P2 | Public shell and type rules; pricing route text specification |
| ONB-01 | Onboarding | Create account / sign in | **Create account** or **Sign in**; narrow brand shell, labelled fields, recovery link, generic error | ONB-01 · P0 | Shared narrow auth layout; flow in `board-onboarding` |
| ONB-01B | Onboarding | Verify / recovery / invitation | Resend, reset, or accept; named context, safe token error, explicit success only after confirmation | ONB-01; invitation acceptance TEN-02 · P0 | Text state patterns; narrow shell |
| ONB-02 | Onboarding | Create workspace | **Create workspace**; name, address availability, timezone, persisted starter confirmation | ONB-02 · P0 | `board-onboarding` |
| ONB-03 | Onboarding | Guided setup | **Next unfinished step**; named progress, template, optional brand, preview/publish, remind me later | ONB-03 · P0 | `board-onboarding`; responsive stack rules |
| WS-01 | Workspace | Home dashboard | **Add lead** or available work; scoped counts, Up next, recent enquiries, one status callout | CRM-01/03/04, TEN-01 · P0 | `board-workspace`; `board-workspace-mobile` |
| WS-02 | Workspace | Leads list and detail | **Add lead** / **Add follow-up**; search/filter, scoped table, summary, enquiry and timeline | CRM-01/02/04 · P0 | `board-workspace`; `board-workspace-mobile` |
| WS-03 | Workspace | Enquiries inbox/detail | **Convert to lead**; preserved source message, read/assign state, explicit duplicate-safe link | CRM-03, PUB-03 · P0 | Inbox rules and cards; same staff shell |
| WS-04 | Workspace | Follow-up queue | **Open** or **Mark complete**; Due/Overdue/Upcoming filters, local timezone, text due state | CRM-04 · P0 | Follow-up card in workspace; queue specification |
| WS-05 | Workspace | Team and invitations | **Invite member**; member role/status, owner-only transfer, revoke/deactivate confirmation | TEN-02 · P0 | Staff shell, dialog rules, role explanations |
| WS-06 | Workspace | Settings, plan/usage, audit, export | **Save changes** or permitted plan action; scoped tabs, exact limits, owner controls, neutral restrictions | TEN-01/03/04 · P0/P1 | Staff shell, alerts and forms |
| WBL-01 | Website builder | Overview and template gallery | **Edit draft** / **Apply to draft**; live/draft state, three template choices, asset controls | WBL-01/02/07 · P0 | `board-builder`; brand and page editing in panel |
| WBL-02 | Website builder | Page and section editor | **Save draft**; page/section navigator, schema form, move up/down, protected preview | WBL-03/04/05/06/08 · P0 | `board-builder`; mobile mode separation |
| WBL-03 | Website builder | Theme controls | **Apply to draft**; colours, typography, density, contrast warnings, reset confirmation | WBL-03/08 · P0 | `board-builder` preview and design controls |
| WBL-04 | Website builder | Preview, history, publish, rollback | **Publish changes** / **Restore as draft** / **Rollback live website**; preflight, status, actor/time, preserved draft | WBL-06/07/08 · P0 | Builder top bar and publication state rules |
| WBL-05 | Website builder | Hostnames/domains | **Enter hostname** / **Check status**; DNS and certificate states, active HTTPS link, removal | PUB-05 · P1 | Text specification; responsive snippet rules |
| PUB-01 | Public website | Published home/content | **Send enquiry**; tenant header/nav, hero, programmes, optional sections, footer | PUB-01/02/04 · P0/P1 | `board-public-site`; two themes, mobile views |
| PUB-02 | Public website | Enquiry form and confirmation | **Send enquiry**; labelled fields, field errors, read-only disabled form, post-commit receipt | PUB-03 · P0 | `board-public-site`; phone form and confirmation |
| PUB-03 | Public website | Protected draft preview | **Back to editor** where permitted; persistent not-public banner, isolated preview | WBL-06, PUB-01/02 · P0 | `board-public-states`; [Builder preview and publication rules](06-Website-Builder.md#5-screen-wbl-04--preview-history-publish-and-rollback) |
| PUB-04 | Public website | Tenant 404 / missing page | **Return home**; branded not-found shell and approved contact path | PUB-01/04 · P0/P1 | `board-public-states` |
| PUB-05 | Public website | Unpublished / suspended / unknown host | No action to disclose; neutral non-tenant state with safe retry/support path where approved | PUB-01 · P0 | `board-public-states` |
| ADM-01 | Platform admin | Overview | **Find a tenant**; safe totals, attention list, P2 capacity absent or not enabled | PLT-01/04 · P0/P2 | `board-admin`; operator scope header |
| ADM-02 | Platform admin | Tenant directory | **Open tenant**; safe search/status filters, plan/status/quota summaries, no contact data | PLT-01 · P0 | `board-admin` |
| ADM-03 | Platform admin | Tenant summary/support/status | **Open support case** / **Suspend** / **Reactivate**; metadata only, reason, explicit before/after state | PLT-01 · P0 | `board-admin`; status confirmation rules |
| ADM-04 | Platform admin | Plan catalog and allocation | **Create plan** / **Assign allocation**; explicit limits, period, offline/manual record, transition | PLT-02 · P0 | `board-admin`; allocation card |
| ADM-05 | Platform admin | Capacity and billing extensions | **Not enabled in P0**; measured-data and provider-state rules only when separately approved | PLT-03/04 · P2 | Scope notes; no fabricated data panel |
| STU-01 | Student portal (proposed) | Invitation/sign-in | **Sign in to continue**; named consultancy, separate identity, neutral denied state | P-EXT · added proposal | `board-student`; narrow invitation shell |
| STU-02 | Student portal (proposed) | Home and next update | **Read update**; consultancy context, next shared update, chronological list, empty state | P-EXT · added proposal | `board-student`; desktop and mobile |
| STU-03 | Student portal (proposed) | Shared update detail | **Back to updates**; readable shared content only, timezone-aware date, no staff CRM data | P-EXT · added proposal | `board-student`; same reading column |
| STU-04 | Student portal (proposed) | Own receipt list / account | **Open receipt** or **Sign out**; limited own enquiries only, relationship selector, privacy route | P-EXT · added proposal | Student shell; state rules |

## 3. Coverage check

- **Seven surfaces:** X1 marketing, X2 onboarding, X3 workspace, X4 builder, X5 public sites, X6 platform admin, X7 student portal. The sitemap, navigation rules, and handoffs are in the [Experience Map](00-Experience-Map.md).
- **Three reference viewports:** 360, 768, and 1440 px. The board shows desktop reference layouts for marketing, workspace, builder, public websites, platform admin, and the student portal. It adds selected mobile examples for the workspace, builder, both public themes, and student portal. Tablet behavior is specified in the experience documents and responsive rules; the board does not include a separate visual mock for every screen at every viewport. The register and experience documents are authoritative where a panel is not shown.
- **Shared components:** the board includes actual visual examples of buttons, fields, cards, tables, dialogs, and loading/empty/error/success/disabled states. The [component specification](02-Components-and-Patterns.md) defines the rest.
- **Baseline feature coverage:** MKT-01/02; ONB-01/02/03; WBL-01–08; PUB-01–05; CRM-01–07; TEN-01–04; PLT-01–04. CSV import (CRM-07) uses the onboarding-style mapping/preview/confirm pattern: file → map columns → preview valid/invalid/duplicates → explicit commit → summary/rejected export. Appointments and pipeline configuration (CRM-05/06) use the shared form, table, and confirmation patterns within the lead/workspace shell; they are P1 and do not appear as active controls in the P0 wireframe. No new product priority is assigned by this register.
- **Added scope:** only the student portal patterns are `P-EXT`. They do not change the baseline inventory or imply automatic student account creation from a website enquiry.
- **Implementation:** none. This is a specification and visual-wireframe package, not a tested UI or a deployed application.
