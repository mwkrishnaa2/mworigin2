# Deployment and Environment Handover

## Supported repository deployment shape

- Docker Compose with PostgreSQL, Redis, backend, worker, frontend and Caddy.
- Backend and worker Dockerfiles.
- `/health` and `/ready` endpoints.
- Production settings fail closed for weak secrets, SQLite, missing Redis, insecure cookies,
  missing external-order signatures and missing trusted proxies.

## Environment categories

- Application: `ENVIRONMENT`, `SECRET_KEY`, `PUBLIC_BASE_URL`, `CORS_ORIGINS`, `COOKIE_SECURE`.
- Database: `DATABASE_URL`.
- Queue: `REDIS_URL`.
- Media: `UPLOAD_DIR`, `MAX_UPLOAD_BYTES`, `CREATOR_MEDIA_*`, `S3_*`.
- Meta: `META_APP_ID`, `META_APP_SECRET`, `META_REDIRECT_URI`, `META_GRAPH_VERSION`,
  `META_OAUTH_SCOPES`, `META_TOKEN_KMS_KEY_ID`, `META_WEBHOOK_VERIFY_TOKEN`.
- Proxy/network: `TRUSTED_PROXY_CIDRS`, `REQUIRE_EXTERNAL_ORDER_SIGNATURE`.

## Deployment blockers

- Render service identity.
- Render repository/branch mapping.
- Production domain and API domain.
- Database owner/backup/restore.
- Persistent media.
- Redis and worker service.
- Meta live credentials.
- Rollback and smoke-test owner.
