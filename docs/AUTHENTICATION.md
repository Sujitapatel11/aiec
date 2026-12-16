# Authentication and Authorization

## Scope and security contract

This document describes the implementation on `feature/auth-identity-membership`.
It is not a production deployment sign-off.

- A Django user is a platform identity, not automatic tenant access.
- Tenant roles are authoritative only through an active `ConsultancyMembership`
  belonging to an active `Consultancy`.
- Tenant authorization must not be inferred from Django `is_staff`,
  `is_superuser`, or groups.
- Platform superuser status does not bypass tenant membership.
- A user with multiple active memberships must select one using
  `X-Consultancy-ID`; ambiguous resolution fails closed.
- Student portal identity is resolved through an active-tenant
  `StudentProfile`, independently of staff membership.
- Tenant-scoped querysets and endpoint authorization are security boundaries.
  Frontend route guards are not authorization controls.

## Implemented on this branch

### Identity and tenant resolution

- `get_active_membership_for_user()` returns exactly one active membership,
  rejects inactive memberships/tenants, rejects malformed tenant IDs, and
  requires explicit selection when multiple active memberships exist.
- `get_active_consultancy_for_user()` remains as a compatibility wrapper.
- Login resolves owner/admin/staff roles from membership records and students
  from their active consultancy student profile.
- Login rejects a role mismatch and does not grant tenant access based on
  global Django flags or groups.
- Successful login rotates the user's DRF token, invalidating the previous
  token.

### Session and credential lifecycle

- `ExpiringTokenAuthentication` enforces an absolute token lifetime controlled
  by `AUTH_TOKEN_TTL_SECONDS` (default 12 hours).
- Logout deletes the user's DRF token.
- Password-reset confirmation uses Django's signed reset-token generator,
  the configured `PASSWORD_RESET_TIMEOUT`, generic invalid-link responses,
  password validation, and token invalidation after password change.
- Staff/admin-initiated student and staff password resets are tenant-scoped
  and invalidate existing DRF tokens.
- Login and password-reset request endpoints have configured DRF throttles.
  Production deployments with multiple workers must use a shared cache for
  effective cross-worker rate limiting.

### Authorization and regression coverage

- Lead and student access paths use active tenant membership and staff
  assignment/enrollment scope.
- Application access paths check student ownership or tenant staff access.
- Cross-tenant and cross-student object lookups conceal inaccessible records
  with not-found responses where the endpoint uses scoped lookup.
- Tests cover membership resolution, inactive membership/tenant behavior,
  multi-tenant selection, platform superuser isolation, student/application
  access, lead workflows, password reset, and related authorization behavior.

## Remaining acceptance gates

Feature 1 is **not complete** until all of the following are verified:

1. The full backend regression suite passes in CI on the final branch head.
2. Authentication-specific tests cover login role mismatch, ambiguous tenant
   selection, inactive users, token rotation, expiry, logout, password-reset
   single-use/expiry, and token invalidation.
3. Security tests verify tenant isolation and authorization for every
   sensitive endpoint family, including nested resources and file/document
   access; no endpoint may rely on frontend checks.
4. A security review confirms no unresolved critical/high findings.
5. Production settings are verified with the actual hosting environment:
   strong secret, explicit hosts/origins, HTTPS termination, secure cookies,
   shared throttling cache, and correct token lifetime.
6. Frontend credential storage is reviewed separately. The current frontend
   implementation has used browser local storage; it must not be described as
   secure against XSS. A safer credential/session design must be agreed and
   tested before the end-to-end auth feature is signed off.
7. This document and the PR description match the final tested implementation.

## Operational constraints

- SQLite CI checks do not prove production database behavior.
- Production environment variables and deployment configuration have not
  been independently verified.
- No production migration, merge, or deployment is authorized by this work.
- Do not weaken permissions or change forbidden responses merely to make a
  regression test pass. Tests must reflect the documented security contract.
