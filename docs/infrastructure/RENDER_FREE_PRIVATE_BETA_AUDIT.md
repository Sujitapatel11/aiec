# AIEC / UrmiNexus — Render Free Private-Beta Infrastructure Audit

**Status:** In progress  
**Scope:** Existing Django backend on Render Free  
**Budget:** Strict ₹0. No paid resources, upgrades, or automatic paid fallbacks.  
**Release posture:** Private beta only. This document does not certify production readiness.

## 1. Existing Render service (read-only inspection)

- Service: `aiec-1`
- URL: `https://aiec-1.onrender.com`
- Region: Singapore
- Plan: Free
- Repository: `Sujitapatel11/aiec`
- Branch: `main`
- Root directory: `backend`
- Build command: `./build.sh`
- Start command: `gunicorn aiec.wsgi:application`
- Health check path: not configured
- Auto deploy: enabled on commits to `main`
- Latest inspected deployment: failed on commit `aec302923aa401495e81e7e3c2f994a1d42bcfeb`

The older Render service `aiec` is suspended and is out of scope. Do not modify it.

## 2. Confirmed deployment failure

The failed build installed the packages in `backend/requirements.txt`, then Django failed while loading settings during `collectstatic`.

Exact exception:
```
RuntimeError: CORS_ALLOWED_ORIGINS must be explicitly configured in production.
```

This was a configuration failure, not a dependency-installation failure. The Render environment-variable listing subsequently showed the *names* `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` present. The values are intentionally not exposed in this audit. Their correctness still needs verification in the Render dashboard, and the failed deployment has not been retried.

## 3. Confirmed compatibility and release blockers

| Area | Finding | Status |
|---|---|---|
| Python runtime | Repository has `backend/runtime.txt` specifying Python 3.11.9; failed Render build logs show Python 3.14.3. Runtime selection is inconsistent and must be resolved before retry. | BLOCKED |
| Dependencies | Pinned Django 4.2.7, DRF 3.14.0, Gunicorn 21.2.0 and supporting packages installed successfully in the failed build. Runtime compatibility still needs validation under the selected Python version. | PARTIAL |
| Build script | `build.sh` installs requirements, runs `collectstatic`, then runs `migrate`. A settings import failure currently stops the build at static collection. | BLOCKED |
| CORS / CSRF | Production settings require explicit values. Environment key names now exist, but values have not been independently verified. | BLOCKED |
| Database | Production settings require `DATABASE_URL` and reject SQLite. Render key name exists; provider, plan, backup and connection settings need audit. | BLOCKED |
| Redis | Production settings require `REDIS_URL`; Render service currently has no such key. A separate free Redis has not been provisioned. | BLOCKED |
| Static files | WhiteNoise compressed manifest storage is enabled; build runs `collectstatic`. Must verify manifest generation and static serving after settings are valid. | NOT TESTED |
| Media storage | Cloudinary integration/dependency exists. Actual upload configuration, account separation and fallback behavior need inspection. | NOT TESTED |
| Health check | Root URL returns a simple JSON response; Render health check path is empty. Endpoint currently does not verify database/cache readiness. | PARTIAL |
| HTTPS proxy | SSL redirect is enabled by default; trusted proxy header is opt-in. Render proxy behavior must be verified before changing this setting. | NOT TESTED |
| Availability | Render Free services can sleep and have no production SLA. This is acceptable only for a restricted private beta with disclosed cold starts. | RISK ACCEPTED FOR PRIVATE BETA ONLY |

## 4. Zero-cost constraints

- Do not create paid Render resources or upgrade the service.
- Do not create AWS resources.
- Do not reuse SoulCare Redis, database, storage or credentials.
- Do not add a paid fallback or automatic upgrade.
- Do not expose secrets in logs, commits, issues or documentation.
- Do not deploy until required environment values and data persistence/recovery are verified.
- If a required free-tier provider cannot be used without billing enrollment, stop and report the blocker.

## 5. Required next audit steps

1. Confirm Render's supported Python version-selection mechanism and align it with the repository runtime declaration.
2. Verify CORS, CSRF, ALLOWED_HOSTS and database variable values without copying secrets into chat.
3. Inspect database provider plan, persistence, connection limits and export/restore procedure.
4. Decide whether Redis is mandatory for the private-beta release. Do not silently replace shared throttling with per-process memory cache.
5. Audit media upload configuration and persistent storage behavior.
6. Add a database-aware health/readiness check only after its operational semantics are defined.
7. Run local/CI checks on the selected Python version, including Django checks, migration consistency and regression tests.
8. Deploy only after all required checks pass; verify health, static files, migrations and logs.


## 7. Follow-up inspection — 2026-12-16

The GitHub Actions run for commit `b6a8e1fdce002c3380b08f612cbd68d4292bd717` passed both existing jobs (SQLite backend checks and frontend production build). This does **not** prove PostgreSQL compatibility.

A read-only Render workspace inventory found:

- The `aiec-1` web service is still on the Free plan in Singapore, with auto-deploy enabled for `main`.
- Its environment-variable names include `DATABASE_URL`; secret values were not retrieved or exposed.
- No PostgreSQL instance belonging to this workspace is currently listed for AIEC.
- The only listed PostgreSQL instance is `sujiportfolio-db`, a separate project's Free database. It is suspended due to billing and its recorded expiry date is 2026-12-11. It is not an AIEC database and must not be connected to AIEC.
- The service has no `REDIS_URL`. The database-cache fallback is therefore the intended zero-cost private-beta option only if the configured AIEC database is durable and supports it.

### CI coverage added

A separate GitHub Actions PostgreSQL 16 service job now applies Django migrations, creates the cache table twice to check repeat-deploy behavior, and performs a cache read/write/delete using the production database-cache settings. The workflow narrows default permissions to read-only; the frontend lockfile recovery step retains write permission only at its job scope.

The PostgreSQL job is ephemeral CI infrastructure, not a hosted production database and not a paid Render resource. Its result must be checked before treating this implementation as validated.

### Current gate

**BLOCKED — AIEC database provider and persistence are unverified.** Do not deploy, create a paid resource, or reuse another project's database. The Render `DATABASE_URL` value must be inspected privately in the Render dashboard to identify the provider/host and verify plan, persistence, connection limits, expiry, backups and restore/export capability. Never paste the full URL or credentials into chat or commit them.

The PostgreSQL CI job validates database/cache compatibility, but cannot prove that the actual Render database has durable storage or a working recovery path.


## 8. Persistent file-storage audit — 2026-12-16

The backend does not store student documents or video testimonials on the Render filesystem. Both upload paths call the Cloudinary service:
- Student documents are uploaded to `aiec/student_documents`.
- Video testimonials are uploaded to `aiec/video_testimonials`.
- Database rows store the resulting Cloudinary URL and public ID.

The AIEC Render service's current environment-variable key inventory contains:
`ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`, `DEBUG`, `OPENAI_API_KEY`, and `SECRET_KEY`.
No `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, or `CLOUDINARY_API_SECRET` keys are configured.

Consequently, student-document and video-testimonial uploads currently return a storage-not-configured error. This is a verified functional blocker, not merely a backup concern. The code fails closed rather than saving sensitive documents to ephemeral local disk, which is safer than silently losing files, but upload functionality is unavailable until a persistent object-storage provider is configured and tested.

Do not switch student documents to Render local disk: free web-service filesystems are not a durable shared storage layer and must not be treated as backups. Before enabling uploads, verify provider free-tier quotas, file size/type controls, private access/signed delivery for sensitive student documents, deletion semantics, export/recovery, and tenant-isolation tests. Public video testimonials and private student documents must not share public access rules.

### Storage gate

**BLOCKED — persistent object storage credentials/provider are not configured on AIEC-1.** No credentials were retrieved or added. No uploads were tested against a live provider. The current implementation remains fail-closed.

## 9. Release gate

The service remains **PRIVATE BETA / NOT PRODUCTION READY** until:

- the selected Python runtime matches CI and Render;
- production settings load with verified environment values;
- the AIEC database provider, persistence, expiry, limits and restore/export path are verified;
- PostgreSQL migrations and database-backed cache integration pass CI;
- throttling/cache behavior is safe for the chosen single-instance topology;
- uploads are durable and access-controlled;
- health/readiness checks work;
- frontend authentication migration and end-to-end security tests pass;
- deployment and rollback procedures are documented and tested.

No deployment was triggered as part of this audit.
