# Private Student Document Access Audit

**Date:** 2026-12-16  
**Repository:** `Sujitapatel11/aiec`  
**Base:** `infra/render-free-compatibility-audit`  
**Status:** Partial remediation implemented on `security/private-document-access-audit`; PR #8 is open. CI and review are pending.

## Authenticated storage implementation (branch work in progress)

- New uploads are configured for Cloudinary `type=authenticated` with `resource_type=image`; the supported document formats are PDF, JPG, JPEG and PNG.
- New `StudentDocument` records store `storage_type=authenticated`; existing records default to `legacy_public` and remain blocked from download.
- Authorized download requests generate a five-minute Cloudinary private download URL only for records explicitly marked authenticated.
- Responses are marked `Cache-Control: private, no-store` and `Referrer-Policy: no-referrer`; the URL is a short-lived bearer credential and must not be logged or cached by clients.
- Tests cover authenticated URL issuance, provider failure, and fail-closed legacy records.

## Verification still required before production

- Confirm the Cloudinary account/plan supports authenticated delivery for this cloud and the private-download API returns a usable URL for each supported format. No Cloudinary account credentials or live asset were available for verification.
- Verify the generated URL with a real uploaded PDF and image; check expiry and unauthenticated access from a separate browser.
- Legacy assets were previously uploaded with public delivery. Marking their records legacy does not revoke already-public URLs. Inventory, migrate to authenticated assets, then explicitly invalidate/delete old public assets; do not bulk-delete without backup and ownership review.
- Confirm CDN/browser logs and frontend telemetry do not record signed URLs. Frontend should request the authenticated API and open the returned URL only after a successful response.
- Run the full CI matrix and a security review before merge. Do not deploy until storage account behavior and migration are verified.

## Executive finding

Student document access is checked at the Django API layer for list, upload, verify, and delete operations. The current branch removes direct `file_url` and provider `public_id` disclosure from the student-document serializer and returns an authenticated application download URL. Application checklist and offer-detail serializers also return that same application URL rather than the provider URL. The authenticated download route is now registered and applies tenant, student ownership, and staff-assignment checks.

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

4. `StudentDocument` still stores legacy `file_url` and `public_id`. The new authenticated download endpoint is an authorization gate only; it deliberately returns HTTP 503 for authorized requests until private storage delivery is configured. It never redirects to the legacy URL.

## Remediation status

Implemented in the current branch (pending CI/review):
- Removed direct storage URL/provider identifier from `StudentDocumentSerializer`.
- Application checklist and offer detail expose only the authenticated application download URL.
- Registered `GET /api/documents/<id>/download/` and added authentication, active tenant, student ownership, owner/admin, and assigned-staff authorization checks.
- Missing and unauthorized IDs return the same 404 response.
- Authorized downloads return 503 with `Cache-Control: private, no-store` until private storage delivery exists; legacy URLs are never used as a fallback.
- Added `test_private_document_access` to the backend CI regression command.

Not yet verified: CI execution, nested serializer regression tests, frontend compatibility, actual private object delivery, legacy asset remediation, and storage provider configuration.

## Required remediation — security-first sequence

### A. Stop disclosing direct storage URLs

- Remove `file_url` and provider `public_id` from student-facing and staff-facing serializers and nested application/offer representations.
- Replaced direct provider URL disclosure with `/api/documents/<id>/download/` in the serializers. The URL is registered as `student-document-download`.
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
- Pending: issue a very short-lived signed download URL only after authorization, or stream the file through the backend if the selected provider cannot safely sign private downloads. Current endpoint returns 503 and fails closed.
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
- Nested application checklist and offer serializers never return direct file URLs (implementation present; dedicated regression tests still required).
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

**Current release gate: BLOCKED.** The API authorization gate is partially implemented, but actual private delivery is intentionally disabled. Do not enable student document downloads/uploads or claim private document storage until CI passes, serializer tests and frontend compatibility are verified, private object delivery is configured, and legacy assets are remediated.
