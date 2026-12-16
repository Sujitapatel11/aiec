# Student Data Privacy & Retention — Feature 5 Audit

**Status:** Audit baseline only; no destructive behavior changed.  
**Branch:** `security/student-data-privacy-retention`  
**Audit base:** `main` at the time of review.  
**Scope:** Django student lifecycle, student records, document metadata, related records, and the currently inspected API routes/serializers.

## Executive findings

This feature is not ready for implementation by simply adding a delete button or an export endpoint. The existing student deletion path is destructive and incomplete for a privacy lifecycle: it hard-deletes the student and linked Django user, relies on database cascades for related records, and does not coordinate external file deletion or preserve an auditable deletion record.

### Confirmed findings

1. **Student deletion is an immediate hard delete.** `DELETE /api/students/<pk>/` is restricted to consultancy owners/admins, then calls `student.delete()` followed by `user.delete()`. There is no confirmation token, cooling-off period, deletion request state, or deletion job in this path.
2. **Database cascades remove operational and financial history.** The inspected model relationships include cascading deletion from StudentProfile to Application, ProcessStep, StudentDocument, CounsellingNote, FollowUp, Task, and Appointment; Payment cascades from ProcessStep. Deleting a student can therefore erase payment records and application/process history. This must not be treated as a routine user-account cleanup.
3. **External storage is not part of the student cascade.** StudentDocument rows cascade with StudentProfile, but Cloudinary assets are external objects. The student hard-delete path does not call the document provider deletion helper. This creates a risk of orphaned files and prevents a reliable proof of erasure.
4. **Document metadata is exposed by the baseline serializer.** On `main`, `StudentDocumentSerializer` includes `file_url` and `public_id`; the student profile serializers embed documents. PR #8 separately addresses private document access and remains unmerged. This audit does not assume that PR is released.
5. **Student data is spread across related records.** The inspected models include applications/offers/timeline/workflow progress, process steps/payments, documents, counselling notes, follow-ups, tasks, and appointments. An export or deletion workflow must inventory these relationships explicitly.
6. **Tenant scoping exists in the student detail path.** The detail view scopes the student queryset to the active consultancy; staff visibility is further restricted. Any new export, deletion-request, or audit endpoint must preserve equivalent tenant and role checks.

## Risks requiring decisions before implementation

- **Financial/legal retention:** Payment and accounting-related evidence may need retention even when a student account is closed. Do not cascade-delete financial records until the business/legal retention policy is defined for Nepal and relevant destination-country processes.
- **Erasure vs. anonymization:** Decide which personal identifiers can be erased, which records must be retained, and whether retained records can be irreversibly pseudonymized.
- **External files:** Define an idempotent deletion process for each provider, with retryable states and verification. Never report erasure complete merely because a database row was deleted.
- **Backups:** Define backup retention and expiry. Deleting from the live database does not immediately remove copies in backups.
- **Audit evidence:** Record who requested, approved, and executed a sensitive export or deletion, when it happened, its tenant, scope, outcome, and correlation ID. Do not log document contents, credentials, signed URLs, or unnecessary personal data.
- **Exports:** Exports must be tenant-scoped, authenticated, permission-checked, short-lived, non-public, and excluded from caches. Avoid sending exports through email.

## Required feature boundaries

### 5A — Student data inventory and policy (this audit)
- Enumerate all student-linked tables and external storage objects.
- Define retention categories and legal holds.
- Define export format and included/excluded fields.
- Define deletion vs. anonymization semantics and backup expiry.
- Define role permissions and approval requirements.

### 5B — Audited data export
- Student self-service export limited to the authenticated student's own tenant-scoped record.
- Admin-initiated export only for students within the admin's consultancy.
- Include structured records and a manifest; include documents only through a secure, short-lived delivery mechanism.
- Audit request, generation, download, expiry, and failure.
- Never expose provider public IDs or permanent public file URLs.

### 5C — Safe account closure and deletion workflow
- Replace immediate hard delete with a stateful request/review workflow.
- Block deletion when a legal/financial hold exists.
- Preserve required financial evidence and audit events.
- Remove or anonymize personal data according to an approved policy.
- Delete external files through retryable, verified jobs.
- Track backup expiry and report completion honestly.
- Make retries idempotent; do not partially erase and silently mark success.

### 5D — Sensitive-data access audit
- Record read/export/download/update/delete events for high-risk student data.
- Tenant-scope every event and restrict audit-log access.
- Make audit records append-only at the application layer and protect them from ordinary tenant admins.
- Minimize logged personal data.

## Acceptance criteria

- Cross-tenant access to export, deletion, and audit events is denied without revealing whether another tenant's student exists.
- Student self-service can access only their own data.
- Staff access is limited to assigned students; owner/admin access is limited to their consultancy.
- Export artifacts are private, short-lived, non-cacheable, and automatically expire.
- Deletion is not marked complete until database actions, provider object actions, and required retention handling are verified.
- Financial records are not silently destroyed by student deletion.
- Every sensitive operation produces a tenant-scoped audit event without storing secrets or document contents.
- Tests cover authorization, tenant isolation, retries, partial provider failures, legal holds, and data minimization.

## First implementation gate

Do not implement destructive deletion yet. First complete the data inventory and approve the retention matrix. The safest first code increment after policy approval is an append-only, tenant-scoped audit-event foundation, followed by export. Replace the current hard-delete path only after financial retention and external storage behavior are defined.

## Files inspected

- `backend/api/models.py`
- `backend/api/views.py`
- `backend/api/serializers.py`
- `backend/api/urls.py`

This document records code-level observations from the inspected `main` branch. It is not a legal opinion, a live production-data inventory, or proof that external storage/backups have been erased.
