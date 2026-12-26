# Database and Migration Handover

## Migration head

- Current migration head: `reelio010`.
- Migration graph includes MWOrigin CRM/App Ecosystem and Reelio merge revisions.
- Development/tests use SQLite.
- Production is required to use PostgreSQL.

## Verification

- Complete backend suite: 129 tests.
- Fresh disposable PostgreSQL 16 upgrade passed.
- Disposable PostgreSQL downgrade `-1` and reupgrade passed.
- Custom-format dump and isolated restore passed.
- Restored Alembic head: `reelio010`.

## Startup behavior

The Docker entrypoint runs `alembic upgrade head` at startup. Production release
should use an explicit migration job or operator-controlled migration step rather
than relying on application startup.

## Blocked verification

- Actual production PostgreSQL version/owner/database.
- Production migration revision.
- Production row counts and historical-data compatibility.
- Production backup existence and restore authority.
- Live backup retention and encryption evidence.
