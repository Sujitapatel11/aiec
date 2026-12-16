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

## 6. Release gate

The service remains **PRIVATE BETA / NOT PRODUCTION READY** until:

- the selected Python runtime matches CI and Render;
- production settings load with verified environment values;
- database persistence and restore have been tested;
- throttling/cache behavior is safe for the chosen single-instance topology;
- uploads are durable and access-controlled;
- health/readiness checks work;
- frontend authentication migration and end-to-end security tests pass;
- deployment and rollback procedures are documented and tested.

No deployment was triggered as part of this audit.
