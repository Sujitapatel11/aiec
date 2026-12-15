# Authentication and Authorization

## Security contract

- A Django user represents a platform identity, not an automatic tenant identity.
- A tenant role is authoritative only when it comes from an active `ConsultancyMembership` for an active `Consultancy`.
- `is_staff`, `is_superuser`, and Django groups must not be used to infer a tenant role.
- Platform superuser status does not bypass tenant membership.
- A user with more than one active tenant membership must select one explicitly with `X-Consultancy-ID`.
- Backend authorization and tenant-scoped querysets are mandatory; frontend route guards are not security controls.

## Current implementation status

### Foundation present on `main`

- `Consultancy` and `ConsultancyMembership` models exist.
- Membership roles are `owner`, `admin`, and `staff`.
- The database enforces one membership row per user and consultancy.
- `get_active_consultancy_for_user()` resolves a single active consultancy and rejects ambiguous membership selection.

### Feature branch: `feature/auth-identity-membership`

- Added `get_active_membership_for_user()`, returning the authoritative active membership record so callers can read its role.
- Preserved `get_active_consultancy_for_user()` as a compatibility wrapper.
- Added regression tests for role resolution, inactive memberships, inactive tenants, and platform superusers without tenant memberships.

## Not yet complete

- Login role resolution still needs to be migrated from global Django flags/groups to membership records.
- Tenant-aware authorization permissions are not yet consistently applied to all endpoints.
- Server-side brute-force protection, token expiry/revocation, and secure frontend token handling remain outstanding.
- The test suite and security checks must pass in CI before this chunk can be accepted.
- Production configuration and actual deployment environment variables have not been independently verified.

## Change control

Work follows: audit → design → implement → test → review → document → commit.

No production database migration, merge, or deployment is authorized by this document.
