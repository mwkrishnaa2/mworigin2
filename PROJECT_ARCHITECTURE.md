# Project Architecture

## Runtime

- Frontend: React 18, TypeScript, Vite.
- Backend: FastAPI, SQLAlchemy 2, Pydantic.
- Database: SQLite in development/tests; PostgreSQL in production.
- Queue: Redis-backed queue with a local worker fallback.
- Media: local filesystem or S3-compatible object storage.
- Authentication: JWT cookie session plus CSRF double-submit protection.

## Core domains

- Canonical `User`.
- Seller commerce, catalogues, inventory, enquiries, quotations and orders.
- Brand accounts and memberships.
- Creator profiles and social posts.
- Brand campaigns and collaborations.
- Seller-linked Brand and external Brand accounts.
- Canonical Product and Seller relationships.
- Admin verification and moderation.
- Developer app marketplace and webhooks.
- First-party advertising and approved promotions.

## Public and private surfaces

Public discovery includes products, sellers, Brand pages, Creator profiles and approved Reels.
Private workspaces require authentication and role/ownership checks.

## Deployment shape

The repository includes Docker Compose with PostgreSQL, Redis, backend, worker, frontend and Caddy.
It does not contain verified Render service configuration or a live deployment blueprint.
