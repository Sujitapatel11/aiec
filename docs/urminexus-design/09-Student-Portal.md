# 09 — Student-Facing Portal (Added Design Proposal)

**Experience:** X7 · **Status:** **P-EXT**, an explicitly requested new surface, outside the approved P0/P1/P2 feature inventory. It is not a student admissions, visa, payments, or document system. The original baseline defines students and guardians as public visitors and enquiry submitters, not portal users. This design proposes a narrow later experience without changing the baseline's launch promise.

## 1. Proposed scope and prerequisites

**Purpose:** an invited student or guardian can see a small set of updates the consultancy explicitly shares with them. It is not a CRM view, a generic chat inbox, a status feed generated automatically from staff notes, or proof of an application/admission outcome.

- **Proposed MVP slice for this extension:** sign-in or accepted invitation, a named consultancy relationship, a home with the next shared update, a list of updates explicitly published to this student, and a way to see their own enquiry receipt references or use an approved contact link. This is a design proposal only.
- **Before a release commitment:** a recorded change to the product baseline, approved fields and lifecycle, data minimisation and retention rules, authorisation tests, an approved invitation/sign-in provider path, and a capacity assessment for the new audience. No acceptance criteria or phase is assigned here.
- **Not included:** automated admission decisions, document upload/storage, payments, sensitive identity data, staff visibility to other students, or two-way internal messaging. Any later addition gets its own scope, policy, and design review.
- **Relationship model:** student/guardian identity is separate from staff membership. A user may have access to more than one authorised consultancy relationship; they select the right one and see its name in the header. A relationship allows only the records explicitly granted to that person. The same person's email in another consultancy or another student record does not grant access.
- **Capacity:** student traffic and data add database, mail, storage, and support load. Do not assume the original free-tier headroom covers this expansion; verify separately before committing.

## 2. Navigation and trust

```text
Student portal entry
├── Sign in / accept invitation
│   ├── verify or register where required
│   └── choose permitted consultancy relationship
└── Portal
    ├── Home: next update and quick links
    ├── My updates
    ├── My enquiries (proposed receipt list only)
    └── Account: relationship and privacy / sign out
```

- **Visual context:** use a light, readable surface, a clear consultancy name and logo supplied in an approved student-visible context. The footer or top bar says **Student portal · powered by UrmiNexus** so the user knows the platform role. Do not use the dark staff rail, CRM menu, internal stages, internal notes, or operator badges.
- **Responsive:** desktop is a single column or 12-column editorial layout with a short top nav. Tablet narrows the content. On mobile, the top bar has the consultancy identity and Menu; bottom navigation is optional only if it remains keyboard/screen-reader friendly and doesn't collide with browser controls. The main next action must not be hidden in a drawer.
- **Content:** show only what the tenant has explicitly chosen to share. Staff private notes and generic CRM activity do not become student updates automatically. A status like **Information requested** is allowed only if the actual lifecycle and content have been approved; do not map CRM stages to student conclusions without review.

## 3. Screen STU-01 — Invitation and student sign-in

**Wireframe:** [Design Board, X7 — Student portal](UrmiNexus-Design-Board.html#x7) (portal home and phone layout); sign-in uses the same narrow shell as onboarding but with distinct student context.

- **Invitation screen:** named consultancy, short explanation (“View updates shared with you by this consultancy”), invited email masked or confirmed, and a primary **Continue** or **Sign in to continue**. Accept only after the intended identity and scope are established; no staff membership is created.
- **Sign-in / registration:** email and password or approved secure sign-in method; the flow should not expose whether an email has an account to an unauthorised person. Recovery uses a single-use, expiring link. If an invite is expired/revoked or assigned to another identity, show a neutral unavailable state and an approved way to contact the consultancy.
- **After sign-in:** if multiple relationships exist, show a clearly labelled list with consultancy name and permitted role (student/guardian if needed); selecting one enters only that relationship. A person with no permitted relationship sees a neutral “No shared updates are available for this account” and sign-out, not other people's details.

**States:** in-flight sign-in prevents repeat; verification failure gives an actionable retry; offline/network error retains email but not password; invitation used/expired is distinguishable from an ordinary wrong password without revealing unrelated records; rate-limit message is safe and clear. Loading a relationship list uses a text progress indicator; no empty message until the authoritative result arrives.

## 4. Screen STU-02 — Student home

**Wireframe:** [Design Board, X7 — Student portal](UrmiNexus-Design-Board.html#x7), with a separate mobile view.

1. **Header:** consultancy name/logo, short nav Home / Updates / Enquiries, and Account/Menu. **Student portal** is visible as a text qualifier; a menu lists the current relationship and account actions.
2. **Greeting and context:** “Your updates from [Consultancy].” Use the student's preferred display name only if approved and available. Keep the relationship label explicit.
3. **Next shared update:** one prominent `UnCard` with an update title, concise description, shared date/time and a link to full update. If a consultancy action is needed, name exactly what the student needs to do, using approved content. Do not show an invented deadline, document request, or decision.
4. **Updates list:** chronological shared updates with unread/new state if tracked. Each item has title, date, and explicit **Read update** link. On mobile stack cards. No hidden automatic “read” based solely on opening the home page unless the approved interaction model supports that state and the status is visible.
5. **Contact help:** an approved consultancy contact path (e.g., public contact route or email) outside the update list. Do not expose a staff member's private contact details.

**States:** loading shows a labelled skeleton for next update and list. First-use empty state: “No updates have been shared with you yet.” with an accurate explanation that the consultancy will share updates here and an approved contact route. Error gives a retry action and preserves the current relationship. A permission revocation replaces content with a neutral relationship-unavailable state, not cached updates. Success after marking an update read, if implemented, is shown by changed state with an accessible announcement, not a toast-only cue.

## 5. Screen STU-03 — Shared update detail

- **Layout:** a back link to Updates, a single `h1`, shared date/time with explicit timezone only when material, and readable body in a 65–75 character column. A status badge is supplemental text, never the only indication of meaning. Attachments are absent unless a separately approved capability and safety review exist.
- **Content:** authored from approved shared-update fields. Do not copy raw internal notes, staff identity, lead stages, private enquiry messages, or the consultancy's entire CRM timeline. Long text wraps; links have clear labels.
- **Actions:** **Back to updates**; optional **I've reviewed this** only if it produces a truthful state and is needed. Do not display a fake reply box, an “Accept offer” button, or a payment CTA in this narrow proposal.
- **States:** loading/error/revoked as on Home. Not-found and no-permission look alike to avoid disclosing existence. An update edited/withdrawn by the consultancy should reflect authoritative current visibility; a withdrawn item is not shown as an active action.

## 6. Screen STU-04 — My enquiries and account

### My enquiries (proposed limited scope)

- A student sees only their own enquiry submissions under the selected consultancy, identified by the receipt/reference returned to them, submission date, interest, and a read-only copy of what they submitted. This is **not** a lead record. No staff owner, CRM stage, internal notes, other students' data, or operator view is shown.
- If this slice is not approved for the first portal release, omit the route; do not show a dead tab. Empty state explains that no receipt is available for this relationship and shows the approved public enquiry route.
- A contact correction should use an approved route, not silently edit the staff's CRM record. If the portal later allows updating a preferred contact method, it is a separately scoped, audited operation with identity verification.

### Account and privacy

- Show the account email, current consultancy relationship, switch relationship only where authorised, and sign-out. A short link to the approved privacy notice explains how to ask the consultancy about information or access; do not invent a statutory deletion deadline or auto-delete promise.
- **Accessibility:** semantic headings, readable line length, keyboard-accessible nav and sign-out, accessible disclosures, focus management, visible labels and errors, sufficient text contrast. Long names and update text wrap at 360 px without horizontal overflow. The consultancy theme cannot override safe focus or error styling. Motion is subtle and respects reduced-motion.
- **Success and safety conditions for future acceptance:** no staff-only or cross-student disclosure; only explicitly shared content appears; the portal does not claim a contact, admission decision, or payment occurred; relationship changes and staff revocation take effect for new requests; unavailable/revoked states do not expose cached private content. These are proposed checks, not an implemented test report.
