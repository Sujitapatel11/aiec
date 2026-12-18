# 10 — Student Portal Scope Reconciliation

**Status:** the student-facing portal is an **added UX proposal**, not a baseline feature. This document is the scope and design approval boundary for X7; [09 — Student Portal](09-Student-Portal.md) contains the screen design.

## Baseline → proposal

| Subject | Approved blueprint baseline | This UX design | Release status |
|---|---|---|---|
| Student/guardian identity | Public visitor or enquiry submitter; no assumed student or guardian accounts | Invitation-only student or guardian portal identity separate from staff | **P-EXT**; not in P0/P1/P2 counts |
| Student-visible information | Public site and an accurate enquiry receipt | Explicitly shared updates and limited own receipt references, if approved | **P-EXT**; not in P0/P1/P2 counts |
| Staff CRM | Internal leads, enquiries, notes, follow-ups, timeline | Portal never shows these as a staff list; only approved shared content crosses | No change to existing CRM scope |
| Admissions, visa, documents, payments | Not in the approved launch scope | Not added; no such controls or implied workflows | Out of scope for this proposal |
| Infrastructure/capacity | Capped pilot and verified provider headroom | Student audience, auth mail, and data must be assessed separately | Must be a gate before a release commitment |

## Required decision before implementation planning

1. **Product owner:** record a change to the approved baseline, a reason, a success measure, and an acceptance plan for the extension. Do not relabel the proposal P0 retroactively.
2. **Consultancy and privacy review:** determine the actual student/guardian audience, lawful and appropriate fields, sharing rules, retention, consent, deletion/export path, and approved notices. Do not assume a jurisdiction, statutory retention period, or legal compliance claim.
3. **Security/architecture:** specify how student identity and relationship authorisation stay separate from staff memberships, how staff withdraw an update or access, and how revoked permissions affect new requests. Plan tests for multiple consultancies, students, guardians, and direct-ID attempts.
4. **Platform operations:** verify mail, database, storage and support headroom, plus the user-support route. No paid provider activation or extra free-tier account is assumed.
5. **Product design:** approve which proposed slice is first. The minimal default for evaluation is portal sign-in and explicitly shared updates; “My enquiries” can be omitted until separately approved.

The portal does not block the approved pilot and does not expand the claim that a staff CRM converts a lead into an admission. No new priority, feature count, code, or deployment is created by this design artifact.
