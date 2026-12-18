# 04 — Registration and Onboarding

**Experience:** X2 · **Audience:** prospective tenant owner, invited staff, returning user · **Blueprint:** `ONB-01`–`ONB-03` (P0), related `TEN-02` (P0).

Onboarding is a **single, resumable task flow**, not a tour of every menu. It moves from a verified identity to an isolated workspace and editable starter draft. It has no staff navigation sidebar until a workspace exists, and it never seeds published content.

## 1. Flow and sitemap

```text
Public entry
├── Create account ──> Check email / verify ──> Create workspace ──> Guided setup ──> Staff home / Editor
├── Sign in ──> current memberships ──> selected workspace ──> Staff home
├── Forgot password ──> reset link ──> set new password ──> Sign in
└── Invitation ──> sign in or register ──> join the named workspace ──> Staff home
```

Routes are proposed in the [Experience Map](00-Experience-Map.md). The authentication screen has a small brand mark, title, short explanation, fields, primary action, and recovery links. Do not place the sign-up form inside a marketing navigation with competing CTAs.

## 2. Screen ONB-01 — Create account

**Wireframe:** [Design Board, X2 — Account and onboarding](UrmiNexus-Design-Board.html#x2) includes the workspace/checklist flow; authentication screens use the same narrow shell.

- **Layout:** max 440 px card or white panel on warm canvas; one column; logo above heading. Optional approved assurance sentence on the right only at wide desktop, and never at the expense of task focus.
- **Fields:** full name, work email, password, and consent/terms acknowledgement only if legally required and approved. State password requirements before entry, not after failure. The field accepts paste.
- **Primary action:** **Create account**. Loading text **Creating account…** and a disabled duplicate submit while in progress. On success, route to verification if required; otherwise move to workspace creation without granting tenant authority.
- **Errors:** “That email and password combination could not be used” must not disclose whether a particular account exists when account enumeration is a risk. Field-format errors are specific. A network failure preserves form values except password handling according to the approved security design; do not falsely say the account was created.
- **Rate limit:** “Too many attempts. Wait a moment, then try again.” Avoid exact security implementation details.

## 3. Sign-in, verification and recovery screens

| Screen | Purpose / layout | Key states and guardrails |
|---|---|---|
| **ONB-01A — Sign in** | Centred form with email/password, **Sign in**, **Forgot password?**, **Create account**. | Loading/disabled retry while submitting; generic invalid credential error; throttled response with safe retry guidance. After sign-in, route to current workspace or a chooser if multiple verified memberships. |
| **ONB-01B — Check email / verify** | Calm status panel showing the masked destination, expiry/retry guidance, and **Resend email** with rate limit. | Does not say verified before the server confirms. Expired/used token explains the safe recovery path. A delivery failure offers a retry, not a perpetual spinner. |
| **ONB-01C — Forgot password** | Single email field and **Send recovery link**. | Generic completion copy for the request; no account-existence disclosure. The email link opens a reset page, never sets a password directly from the link. |
| **ONB-01D — Set a new password** | New and confirmation fields, requirements and expiry message. | Valid token → update and sign-in/recovery path; expired or used → clear safe explanation. No entered password appears in URLs. |
| **ONB-01E — Invitation acceptance** | Named tenant, invited role, short role explanation, and accept/decline choice. | Must sign in/register with the appropriate identity; no other tenant membership created. A stale/revoked invite does not show a success state. Existing membership conflict is explained. |

No separate “forgot username” flow is required: the proposed sign-in identifier is email. Use one appropriate email-first column on mobile, not side-by-side forms.

## 4. Screen ONB-02 — Create your workspace

**Wireframe:** [Design Board, X2 — Account and onboarding](UrmiNexus-Design-Board.html#x2). **Primary action:** **Create workspace**.

- **Title:** “Create your workspace.” **Subtext:** “Your website, team, and enquiries stay in this consultancy’s workspace.”
- **Fields:** workspace name (required); workspace address / slug with a visible `https://{slug}.sites.urminexus.example` example (the production domain must be approved before implementation); timezone (recommended default from an approved setting, explicitly editable). Brand uploads and theme choices are not required to create the workspace.
- **Inline availability:** check the address while typing after a short debounce; always re-check at commit. Show **Available**, **Already taken**, **Try another address**, or **Couldn’t check availability**. A previous “Available” cannot override a server conflict. Never auto-create a tenant on blur.
- **Default starter:** a draft with a starter home and default CRM stages is created only with the workspace; no public site is published. The confirmation appears only after commit succeeds and names the created workspace.
- **Exceptions:** conflict at commit → remain on the form with new name still entered, suggest alternate addresses, no partial tenant; network error → preserve the form and say “We couldn’t confirm your workspace was created. Try again; we won’t create a duplicate.” On an uncertain request, the user must be able to inspect membership after a safe reload rather than being forced to resubmit.

## 5. Screen ONB-03 — Guided setup

**Wireframe:** [Design Board, X2 — Account and onboarding](UrmiNexus-Design-Board.html#x2). **Default primary action:** the next unfinished task.

1. **Header:** UrmiNexus mark, workspace name and role, **Go to workspace**. The **Skip for now** or **Remind me later** action preserves the draft; it does not discard data or label setup complete.
2. **Progress:** compact stepper or checklist with four named steps: **Workspace details**, **Choose a template**, **Brand and content**, **Preview and publish**. Workspace details may already be checked when persisted. Brand assets are optional; label them as optional and do not block publication unnecessarily.
3. **Main task:** context and one recommended next action. A first-time user sees starter draft status, not an empty error. A returning user is placed at the first server-confirmed incomplete step. Show a short “last saved” hint only when reliable.
4. **Bottom:** **Back** where relevant and primary **Continue to templates** / **Open editor** / **Preview website** / **Publish website**. Secondary actions are visually quieter. No multiple competing primary buttons.

| Step | Content | Completion and exceptions |
|---|---|---|
| Workspace details | Confirm name, address, timezone; show success for a persisted workspace. | Server-confirmed settings and owner membership. Address collision handled inline. |
| Choose a template | Three labelled choices with public-page thumbnails: consultancy, university-partnership, compact advisory. Preview the template before applying. | Applying creates or proposes a separate draft; the live snapshot is unchanged. Show which draft will change and the limit if applicable. |
| Brand and content | Upload logo/favicon, change brand colours, replace sample headline and core copy. | Server-saved draft changes; contrast warning surfaces in context. Optional assets do not block. No live-change implied. |
| Preview and publish | Review protected preview, resolve errors, then publish explicitly. | Success only after immutable snapshot is created and live pointer updates as designed. Checklist completes after publication. No preview capability is forwarded as a public link. |

### Loading, empty, error, success, disabled

- **Loading:** workspace creation shows a labelled progress indicator and locks duplicate submission. Step content loads a local skeleton, not a full-page blank.
- **Empty:** no unfinished required tasks → “Your site is published” with View public site and Edit website. No tasks but not published → never show completion; show Preview and publish.
- **Error:** failed step save retains fields and provides retry. A stale page or lost access explains that workspace membership or permissions changed; do not show or save restricted fields.
- **Success:** workspace creation is confirmed by name; each saved edit is acknowledged separately from a published result. A first-publish result includes the actual public URL when available.
- **Disabled:** not verified → verify first; no publish permission → continue editing, and explain that an owner or authorised editor must publish; plan limit → name the limit. If membership is revoked during setup, end the flow with a neutral message and no cross-tenant data.

**Responsive behavior:** stepper labels can wrap on mobile but remain text; don't reduce them to dots only. Template preview cards become a single column, with selection and the Continue action reachable without horizontal scrolling. Long asset filenames wrap. At 768 px, the card column stays focused rather than expanding into an unhelpful ultra-wide form.
