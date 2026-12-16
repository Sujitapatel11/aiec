# Authentication and Authorization

## Scope and security contract

This document describes the authentication/authorization security contract and the production hardening work on `security/backend-production-hardening`.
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
- Login, password-reset request, and password-reset confirmation endpoints have configured DRF throttles.
- Production startup requires a strong explicit secret, explicit allowed hosts, and a Redis URL for shared cross-worker throttle state.
- Production CORS/CSRF origins are explicit environment configuration; wildcard CORS is disabled.
- Production HTTPS, secure cookies, HSTS, content-type sniffing protection, referrer policy, and frame protections are configured in Django settings.
- `DEBUG` defaults to false; production startup fails closed when required secrets/cache/hosts are absent.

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
5. Production environment variables and Redis connectivity are verified against the actual hosting environment, including HTTPS proxy behavior and CORS/CSRF origins.
6. Frontend credential storage is replaced with a server-managed secure session or equivalent design; browser localStorage is not safe against XSS.
7. End-to-end login, logout, refresh/expiry, reset, tenant selection, and role flows are tested in a production-like environment.
8. This document and the PR description match the final tested implementation.

## Operational constraints

- SQLite CI checks do not prove production database behavior.
- Redis has been made a required production dependency for shared throttling; production connectivity and failover still need verification.
- Production environment variables and deployment configuration have not been independently verified.
- No production migration, merge, or deployment is authorized by this work.
- Do not weaken permissions or change forbidden responses merely to make a
  regression test pass. Tests must reflect the documented security contract.
