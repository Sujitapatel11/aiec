# Private Student Document Access Audit

**Date:** 2026-12-16  
**Repository:** `Sujitapatel11/aiec`  
**Base branch:** `main`  
**Implementation branch:** `security/private-document-access-audit`  
**PR:** #8 — open, draft, not merged  
**Status:** Code-level private delivery path implemented; provider/live-asset verification and legacy remediation remain release blockers.

## Implemented on this branch

### Upload and storage metadata
- `upload_document_to_cloudinary()` uploads student documents as Cloudinary `resource_type="image"`, `type="authenticated"`.
- Accepted formats are PDF, JPG, JPEG and PNG.
- New records store `storage_type="authenticated"`, the Cloudinary `public_id`, and an empty `file_url`. Provider delivery URLs are not persisted in the student-document row.
- Existing records default to `storage_type="legacy_public"`; migrations 0018 and 0019 add the storage type and allow an empty `file_url`.

### Authorization and delivery
- `GET /api/documents/<id>/download/` requires authentication.
- Access is checked against student ownership or same-tenant owner/admin membership or assigned-staff policy.
- Missing and unauthorized documents return 404.
- Legacy records fail closed with 503; their stored public URLs are never used as fallback.
- Authenticated records receive a Cloudinary `private_download_url` generated after authorization with a 300-second expiry and attachment delivery.
- API responses set `Cache-Control: private, no-store, max-age=0` and `Referrer-Policy: no-referrer`.
- The frontend helper opens a blank tab synchronously, requests the authenticated API endpoint, validates an HTTPS URL, and navigates only after a successful response. It closes the tab on failure.
- Student-document, application-checklist and offer-detail serializers return application download endpoints rather than provider URLs.

### Deletion
- Document deletion passes the stored delivery type to the Cloudinary deletion helper. The view checks the provider deletion result before deleting the database record.

## Automated validation

Latest recorded PR CI run: **49809941392 — success**.
- Django checks and regression tests (SQLite): passed.
- Frontend production build: passed.
- PostgreSQL database-cache integration: passed.

The private-document test module covers unauthenticated access, student ownership, cross-student denial, tenant isolation, staff assignment, legacy fail-closed behavior, signed URL issuance, provider failure, response cache/referrer headers, and storage URL omission from the base serializer.

The current test suite uses a mocked Cloudinary URL generator. Passing CI proves the application contract and build, **not** real Cloudinary account behavior or end-to-end browser delivery. Dedicated nested-serializer leak tests and real provider verification are still required.

## Cloudinary provider verification — outstanding

Cloudinary's official documentation describes `private_download_url` as a time-limited signed download method and supports authenticated assets. However, the actual AIEC Cloudinary account, plan, credentials, and live assets have not been tested in this project.

Before enabling production uploads/downloads:
1. Confirm the configured Cloudinary product environment and plan support the selected authenticated image delivery and private-download flow.
2. Upload a non-sensitive test PDF and image as authenticated assets.
3. Confirm direct unsigned delivery fails for both original assets.
4. Confirm the API-issued signed download URL works, forces attachment delivery, and fails after expiry.
5. Confirm invalid IDs, wrong tenant, wrong student, unassigned staff, and revoked membership cannot obtain a URL.
6. Confirm signed URLs are not written to application logs, analytics, browser telemetry, or persistent client storage.

Do not use real student identity documents for initial provider testing.

## Legacy public assets — outstanding high-risk work

Existing assets were uploaded before this change and may have public delivery URLs. Setting a database row to `legacy_public` or removing its URL from API responses does **not** revoke an already shared or cached public URL.

Required process:
1. Inventory legacy rows and map each asset to its owner, resource type, and current Cloudinary delivery type.
2. Back up metadata and establish a recoverable migration plan.
3. Copy/re-upload each asset as authenticated and verify the new object.
4. Update the database record only after successful verification.
5. Invalidate and delete the old public asset using the correct resource type and delivery type.
6. Reconcile failures; never bulk-delete or mark a record migrated without confirming the replacement object.

No legacy migration or invalidation has been performed.

## Remaining engineering work

- Add explicit regression tests for nested application checklist and offer-detail serializers, plus upload/list/verify responses, to prove no direct provider URL or storage identifier leaks.
- Add tests for document deletion failure and provider/resource-type handling.
- Verify signed URL expiry and unauthenticated delivery with a real Cloudinary test asset.
- Verify frontend browser behavior and ensure signed URLs are not persisted or logged.
- Review the authorization policy for membership revocation and staff assignment changes.
- Update this audit with test evidence after provider verification.

## Safety boundaries

- No paid infrastructure, new storage bucket, or Cloudinary plan upgrade is authorized by this change.
- Do not use Render local disk for student documents.
- Do not fall back to public URLs for legacy records.
- Do not merge or deploy until the outstanding security and provider verification steps are complete.

## Acceptance criteria

1. No API response exposes a direct student-document delivery URL or provider object identifier unnecessarily.
2. Every download URL is issued only after current tenant, student, role, and assignment authorization.
3. Unsigned access to authenticated originals fails.
4. Signed download URLs are short-lived and expiry is verified.
5. Cross-tenant and cross-student negative tests pass.
6. Frontend document viewing works through the authenticated API without persisting signed URLs.
7. Legacy public assets are inventoried, migrated, invalidated, and reconciled with a rollback plan.
8. CI passes and the implementation receives security review.

**Release status: BLOCKED.** The application code contains a private-delivery path, but real Cloudinary behavior and legacy public asset remediation are unverified. Do not claim production readiness, merge, or deploy based on mocked tests and CI alone.
