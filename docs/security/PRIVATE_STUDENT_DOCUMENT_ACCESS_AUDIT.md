# Private Student Document Access Audit

**Date:** 2026-12-16  
**Repository:** `Sujitapatel11/aiec`  
**Base:** `infra/render-free-compatibility-audit`  
**Status:** Audit complete; remediation not yet implemented

## Executive finding

Student document access is checked at the Django API layer for list, upload, verify, and delete operations. However, the document serializers return the storage `file_url` directly. The same URL is nested in application document-checklist and offer-detail responses.

The current upload helper sends student documents to Cloudinary using `resource_type="auto"` without setting a private/authenticated delivery policy. The implementation does not provide an authenticated download proxy or short-lived access URL. Cloudinary's default upload/delivery behavior must therefore be treated as potentially public until the account's delivery configuration and an actual uploaded test asset are verified.

**Security consequence:** API authorization alone does not protect a file once its direct storage URL has been disclosed. A recipient may be able to fetch the file outside the application's tenant and role checks. This is particularly serious for passports, bank statements, marksheets, and identity documents.

This audit identifies a high-priority exposure path; it does not claim that a specific production document URL was accessed or confirmed public.

## Evidence in the current branch

1. `backend/api/cloudinary_service.py`
   - `upload_document_to_cloudinary()` uploads with `resource_type="auto"`.
   - It returns `secure_url` and `public_id`.
   - No private/authenticated access type or signed-delivery policy is configured here.

2. `backend/api/serializers.py`
   - `StudentDocumentSerializer` exposes `file_url` and `public_id`.
   - `ApplicationDocumentRequirementSerializer.get_document()` exposes `file_url`.
   - `ApplicationOfferSerializer.get_offer_document_detail()` exposes `file_url`.

3. `backend/api/views.py`
   - `list_student_documents()` checks student ownership, consultancy membership, and staff assignment before returning the serializer.
   - `verify_student_document()` and `delete_student_document()` apply tenant and role checks.
   - These checks protect API responses, but cannot revoke or mediate a direct URL already returned to a client.

4. `StudentDocument` currently stores `file_url` and `public_id`; there is no provider-neutral object key or dedicated authenticated download endpoint.

## Required remediation — security-first sequence

### A. Stop disclosing direct storage URLs

- Remove `file_url` and provider `public_id` from student-facing and staff-facing serializers and nested application/offer representations.
- Replace them with a stable application endpoint such as `/api/documents/<id>/download/` (the endpoint name must be confirmed against existing frontend routes before implementation).
- Do not expose bucket names, provider object keys, API credentials, signed URLs, or storage implementation details in ordinary list responses.

### B. Authorize every download

The download endpoint must:
- Require authentication.
- Resolve the document using the caller's active consultancy/tenant context.
- Allow a student only their own active student profile's document.
- Allow owner/admin only within their consultancy.
- Allow staff only for students they are assigned to, using the existing assignment policy.
- Return the same not-found response for missing and out-of-tenant IDs to avoid object enumeration.
- Check the document's current state and tenant membership on every request.
- Issue a very short-lived signed download URL only after authorization, or stream the file through the backend if the selected provider cannot safely sign private downloads.
- Never log signed URLs or sensitive object metadata.

### C. Separate storage policies

- Student documents: private objects only; no public bucket/domain or public ACL.
- Video testimonials: separate public-media policy, and only intentionally published assets may be publicly delivered.
- Never mix private student files with public testimonial assets.

### D. Safe data model migration

- Introduce provider-neutral fields such as `storage_provider`, `storage_key`, and `storage_status` only after the migration and rollback plan is reviewed.
- Keep existing `file_url` data during a compatibility window; do not bulk rewrite or delete historical URLs until each asset is inventoried, copied, verified, and recoverable.
- Treat legacy direct URLs as potentially exposed. A storage migration does not make old public URLs private; revoke, rotate, or re-upload legacy assets as supported by the current provider.

### E. Regression tests required

- Unauthenticated download is denied.
- Student A cannot download Student B's file, including within the same consultancy.
- A student cannot download a document from another consultancy.
- Staff cannot download an unassigned student's document.
- Staff cannot download another tenant's document.
- Owner/admin can access only documents in their own consultancy.
- Nested application checklist and offer serializers never return direct file URLs.
- Direct object URL is not exposed in upload, list, verify, or application responses.
- Expired/invalid signed URL fails after expiry.
- Private bucket/object access without a signed URL is denied.
- Deletion failure does not silently report complete removal; object/database reconciliation is tested.
- Legacy rows without a provider-neutral key fail closed rather than falling back to a public URL.

## Scope boundaries

This change must not:
- Enable Cloudflare R2 billing or create a bucket.
- Add production storage credentials.
- Switch student documents to Render local disk.
- Make student documents publicly accessible to simplify frontend display.
- Merge or deploy without passing the above security tests.

## Acceptance criteria

This feature is complete only when:
1. No API serializer returns a direct private-document URL or storage identifier.
2. Every download is authorized against tenant, student ownership, and staff assignment.
3. Private objects are inaccessible without a valid short-lived authorization path.
4. Cross-tenant and cross-student negative tests pass.
5. Frontend document viewing works through the new API contract.
6. Existing document records have a verified migration/rollback and legacy-asset plan.
7. CI passes, documentation is updated, and the change is reviewed before merge.

**Current release gate: BLOCKED.** Do not enable student document uploads or claim private document storage until this remediation is implemented and verified.
