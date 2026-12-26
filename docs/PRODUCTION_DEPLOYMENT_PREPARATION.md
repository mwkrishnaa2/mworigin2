# MinuteWay Production Deployment Preparation

## Current status

**NO-GO for production deployment.** Repository evidence does not establish a Render account,
service topology, live database, backup, or exact production domain. The public
`mworigin.com` homepage identifies Mworigin and returns live public pages, but `/health`,
`/ready`, and `/api/v1` do not identify a verified MinuteWay backend on that origin.
`instastorygo.com` currently returns Render's suspended-service page and is unrelated
evidence for a deployment target.

No merge, production database write, Render setting change, migration or deployment is
authorized by this document.

## Production target gate

The exact release target must be supplied and verified from the authorized Render account:

- Service ID and service name.
- Render project/environment.
- GitHub repository, branch and build directory.
- Custom domain and API domain.
- PostgreSQL database ID, owner and region.
- Persistent disk or S3-compatible media bucket.
- Backend and worker service configuration.
- Redis/queue service.
- Deploy health check and startup command.

Repository evidence does not contain a Render Blueprint or Render service ID. It cannot
identify whether a live Render service maps to the current GitHub repository.

## Database gate

Verified in this audit:

- Migration head: `reelio010`.
- PostgreSQL 16 disposable upgrade: passed.
- PostgreSQL 16 downgrade `-1` and reupgrade: passed.
- Disposable custom-format `pg_dump`: passed.
- Restore into a separate disposable database: passed.
- Restored Alembic version: `reelio010`.

Not verified:

- Actual production PostgreSQL version and owner.
- Production connection, schema, row counts, constraints and migration revision.
- Production backup existence, encryption, retention and restore authority.
- Production-like historical snapshot upgrade.

Before migration:

1. Record database name, host, engine, version and current Alembic revision.
2. Confirm the database is owned by the intended MinuteWay service.
3. Create an encrypted, timestamped pre-migration backup.
4. Verify backup size and integrity.
5. Restore the backup to an isolated database.
6. Compare row counts and critical constraints against the source snapshot.
7. Apply migrations only to the staging copy first.
8. Obtain a documented rollback plan.

## Migration startup gate

The Docker entrypoint runs `alembic upgrade head` at backend startup. This can block or
partial-migrate a production release without a separate rollout step. Before production
use, change to an explicit migration job or an operator-approved deployment sequence,
and stop automatic startup migration unless the single deployment path is formally
accepted.

## Media gate

The repository supports:

- Local image and verification document storage.
- S3-compatible object storage for general images.
- Creator media bucket storage or local creator media.

Local paths are ephemeral unless backed by a persistent disk. The production deployment
must use persistent disk or private object storage for every uploaded artifact. It must
verify:

- 5 MB general image limit.
- 100 MB creator media limit.
- MIME and file-signature validation.
- Private verification documents.
- Private creator media access through authenticated routes.
- Backup/retention/deletion behavior.
- CORS and direct object-public-access denial.

## Worker gate

Production configuration requires Redis. The repository includes a Redis queue and
worker runner. Release readiness requires:

- One or more worker processes in the target service topology.
- Redis persistence and availability.
- Retry and dead-letter visibility.
- Restart recovery.
- Database/Redis readiness checks.
- Operational alerts.

The in-process fallback is not durable and must not be presented as production queue
availability.

## Secret and integration gate

Required environment names include:

- `ENVIRONMENT`, `SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`.
- `COOKIE_SECURE`, `CORS_ORIGINS`, `PUBLIC_BASE_URL`, `TRUSTED_PROXY_CIDRS`.
- `UPLOAD_DIR`, `MAX_UPLOAD_BYTES`, `CREATOR_MEDIA_DIR`, `CREATOR_MEDIA_MAX_BYTES`.
- `CREATOR_MEDIA_BUCKET`, `S3_BUCKET`, `S3_ENDPOINT`, `S3_REGION`.
- `S3_ACCESS_KEY`, `S3_SECRET_KEY`.
- `META_APP_ID`, `META_APP_SECRET`, `META_REDIRECT_URI`, `META_GRAPH_VERSION`.
- `META_OAUTH_SCOPES`, `META_TOKEN_KMS_KEY_ID`, `META_WEBHOOK_VERIFY_TOKEN`.
- `REQUIRE_EXTERNAL_ORDER_SIGNATURE`.

Values must remain secret. The repository has no verified Meta app review, callback,
encryption key, webhook subscription or provider credential evidence.

## Security gate

Repository and test evidence cover auth, CSRF, tenant and seller isolation, admin
verification, public response allowlists, private proof routes, rate limiting, webhook
security, and media validation. Live provider behavior, PostgreSQL network exposure,
TLS, proxy topology, S3 public-access policy, backup security and browser E2E remain
unverified.

The dedicated security review found no high-confidence vulnerabilities in the reviewed
integration changes. It does not replace a production penetration test or independent
ASVS verification.

## Deployment sequence

1. Verify exact service/database/domain identity.
2. Verify PostgreSQL and application migration revision.
3. Create and validate the pre-migration backup.
4. Restore backup into an isolated database.
5. Deploy migration job to staging and run migration/smoke tests.
6. Deploy backend and worker to staging.
7. Verify `/health`, `/ready`, database, Redis and media storage.
8. Run browser/API smoke tests.
9. Obtain explicit production approval.
10. Back up production database and media inventory.
11. Deploy migration in an operator-controlled step.
12. Deploy backend/worker/frontend.
13. Run canonical smoke tests.
14. If a gate fails, stop traffic or roll back the application and migration per the
    approved plan.

## Rollback procedure

- Record prior image IDs and frontend asset bundle.
- Record prior database migration revision.
- Restore application images first if application-only.
- Do not reverse additive migrations unless a tested downgrade is safe.
- If a migration caused an incompatible schema, restore the verified pre-migration
  backup into a separate recovery database and repoint the application only through
  the approved operator procedure.
- Never drop or rewrite production data as a shortcut.

## Smoke-test checklist

| Check | PASS/FAIL/BLOCKED |
| --- | --- |
| Exact MinuteWay service identity | BLOCKED |
| Production domain and HTTPS | BLOCKED |
| Database identity/version/head | BLOCKED |
| Pre-migration backup | BLOCKED |
| Isolated restore | PASSED locally |
| PostgreSQL migration upgrade/rollback | PASSED in disposable PostgreSQL 16 |
| Redis and worker readiness | BLOCKED |
| Persistent media storage | BLOCKED |
| Meta OAuth and webhook configuration | BLOCKED |
| Authentication and CSRF browser journey | NOT TESTED |
| Seller, Brand, Creator and Admin journeys | NOT TESTED |
| Canonical commerce/payment smoke | NOT TESTED |
| Rollback rehearsal | BLOCKED |
