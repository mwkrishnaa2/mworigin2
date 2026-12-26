# Operations and Recovery Runbook

## Startup

1. Verify secrets and production settings.
2. Verify PostgreSQL and Redis connectivity.
3. Apply migrations through an explicit controlled job.
4. Start worker and backend.
5. Check `/health` and `/ready`.
6. Verify frontend routing and API proxy.

## Backup

1. Capture database name, owner and migration revision.
2. Create timestamped encrypted backup.
3. Verify dump integrity.
4. Restore to isolated database.
5. Compare row counts and critical constraints.

## Media

1. Verify persistent/private storage.
2. Test upload, range read and delete.
3. Verify verification proof access by owner/admin only.
4. Check backup and retention.

## Rollback

1. Stop traffic or maintain a safe degraded state.
2. Record prior image IDs and migration revision.
3. Restore application images for application-only failures.
4. Use a tested backup recovery procedure for migration/data rollback.
5. Run smoke tests before restoring traffic.
