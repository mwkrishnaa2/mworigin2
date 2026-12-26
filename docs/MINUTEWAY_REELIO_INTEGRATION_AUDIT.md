# MinuteWay + Reelio Integration Audit

## Foundation

MWOrigin remains the production foundation. Reelio `feature/creator-brand-workspaces`
at `47fb294157a422ceca9e24cc410dec4bec6f95b5` was compared against the
`integration/minuteway-unified` branch.

## Feature status

| Area | Status | Evidence |
| --- | --- | --- |
| Canonical user identity | Integrated | MWOrigin shared User identity and account types |
| Seller workspace | Already existing | Seller commerce, CRM, inventory, orders and storefront APIs |
| Brand workspace | Integrated | Brand accounts, members, verification and campaign APIs |
| Creator profile and social workflow | Integrated | Profile, Reels/posts, media, moderation, follows and analytics |
| Campaign workflows | Integrated | Create, edit, verify, approve, activate, pause and deadline checks |
| Creator applications and invitations | Integrated | Existing collaboration APIs plus Reelio eligibility checks |
| Public Brand discovery | Integrated | `/public/brands` and `/public/brands/{slug}` |
| Canonical Reel links | Integrated | Brand, seller, product and campaign IDs on creator posts |
| Public Reel discovery filters | Integrated | Hashtag, category and location filtering |
| Admin verification | Already existing | Verification and moderation APIs/tests |
| Contact privacy | Already existing | Controlled workspace and notification behavior |
| Video production/export providers | Partially completed | Upload, media storage and Reel moderation exist; external editing/export provider not verified |
| PostgreSQL | Tested in disposable PostgreSQL 16 | Upgrade, downgrade `-1`, and reupgrade passed |
| Production deployment | Blocked | No verified Render service, domain, backup, or production credentials |

## Verification

- Backend: 129 tests passed.
- Focused authentication/network/migration suite: 31 tests passed.
- Frontend: 10 tests passed.
- Frontend production build passed.
- Migration graph head: `reelio010`.
- SQLite upgrade and rollback/reupgrade passed.
- PostgreSQL 16 upgrade, downgrade `-1`, and reupgrade passed.
- PR CI: backend and frontend checks passed.

## Security scope

Existing and focused tests cover authentication, CSRF, rate limits, tenant/ownership isolation,
seller isolation, admin verification, creator social permissions, media upload validation,
contact/privacy behavior and network boundaries. Secrets were not added to source or logs.

## Production blockers

The following remain unverified and prevent deployment:

1. Exact Render service and repository mapping.
2. Production domain and HTTPS endpoints.
3. Production PostgreSQL database identity.
4. Verified database backup and restore procedure.
5. Persistent media storage and background worker configuration.
6. Production environment secret inventory and validation.
7. External OAuth/provider credentials and callback configuration.
8. Rollback procedure and production smoke-test approval.
