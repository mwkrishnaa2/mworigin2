# MWOrigin Completion Tracker

**Updated:** 2026-12-26
**Branch:** `main`
**Use with:** [Next Agent Handover](MWORIGIN_NEXT_AGENT_HANDOVER.md), [Defect Inventory](MWORIGIN_COMPLETE_DEFECT_INVENTORY.md), and [Production Release Plan](docs/PRODUCTION_RELEASE_PLAN.md).

Statuses describe repository evidence, not live production deployment.

| ID | Priority | Workstream | Status | Exact next action / completion evidence |
|---|---|---|---|---|
| BASE-01 | Done | Protect and preserve working tree | Complete | Branch `main`; no unpushed commits before preservation; all existing changes retained and included in final reviewed commit. |
| PH1-01 | Done with external checks pending | Public data and verification files | Implemented/tested locally | Keep public response/proof protections; separately validate legacy S3, malformed image handling, browser paths and deployed storage access. |
| PH2-01 | Done locally; deployment pending | Webhook SSRF and trusted proxy/rate limit | Implemented/tested locally | Configure real proxy CIDRs, shared Redis and outbound egress only after deployment topology is approved. |
| PH3-01 | Done for SQLite | ORM/Alembic drift | Fresh SQLite clean at `crm003` | Run disposable PostgreSQL and supported prior-schema tests; preserve data and report exact output. |
| SEC-01 | Done locally | Trust/payment evidence provenance | Implemented/tested locally | Seller payment/refund updates now emit `payment.seller_reported` or `payment.seller_refund_reported` with `provider_verified=false`; signed supplier payment events emit `payment.supplier_reported` with supplier evidence. Provider-verified payment remains outside this implementation. |
| PRIV-01 | High | Privacy/proof lifecycle | Partial | Validate image contents, legacy private storage, PII access/export audit, retention/deletion and consent with legal/product decisions. |
| AUTH-01 | High | Registration fixes | Unmerged remote branch | Review `origin/fix/registration-500-audit` commits `867cac8`, `e239a09`; selectively integrate after tests/schema review. |
| APP-01 | High | App Ecosystem Phase 0/1 | Implemented locally; browser/provider checks pending | Developer/test-store APIs, app review/request-changes/version updates, OAuth scope containment, seller install/update/uninstall and replay-safe webhook envelopes are implemented and covered locally. Production topology, live providers and browser journeys remain unverified. |
| OPS-01 | High | Durable queue and production worker | Implemented locally; staging evidence pending | Redis jobs now use pending/processing/dead-letter states, crash recovery, bounded retries and production fail-closed enqueue. Add isolated Redis/PostgreSQL crash/restart evidence before production. |
| OPS-02 | High | Readiness/config validation | Implemented locally; staging evidence pending | `/health` remains liveness-only; `/ready` checks database and Redis. Production startup rejects missing Redis, insecure cookies, unsigned external-order configuration, SQLite runtime, HTTP public URL and wildcard CORS. Compose health checks use readiness. |
| OPS-03 | High | PostgreSQL migration and backup restore | Implemented locally; production RPO/RTO pending | PostgreSQL 16 fresh upgrade reached `667daf571701`; `alembic check` passed; `pg_dump` custom-format restore preserved a canonical user and revision; merge-head downgrade/re-upgrade preserved data. Production backup policy, media restore and RPO/RTO remain external decisions. |
| SEC-02 | High | Deployment network boundary | Implemented locally; live topology pending | Production Compose separates edge/internal networks, DB/Redis are internal-only, trusted proxy CIDRs are fail-closed, frontend proxies internally, and worker entrypoint is corrected. Confirm actual hosted proxy CIDRs and platform/firewall egress separately. |
| ADMIN-01 | Medium-high | Admin PII access controls | Partial | Complete route-by-route read/export audit and retention inventory; test admin role, masking and tenant isolation. |
| FLOW-01 | Medium | Browser acceptance | Not verified | Run customer/seller/Brand/Creator/Admin key journeys in an available browser runner; no browser suite was available this session. |
| ADS-01 | Medium | Sponsored Ads completeness | Partial | Finish policy-approved budget/fraud/moderation/billing gaps; no organic rank influence; do not report click/referral as sale. |
| BRAND-01 | Medium | Brand/Creator lifecycle | Partial | Scope and test remaining memberships, campaign/collaboration lifecycle, creator compensation boundaries and reports. |
| META-01 | Blocked | Instagram/Meta | External access required | Obtain authorized app/account/scopes/KMS/callback; verify a real test connection and revocation before claiming integration. |
| PRIV-02 | Blocked | Unified analytics/AdSense | Legal/product/external approval required | Do not add visitor tracking or enable AdSense until purpose, consent, retention/deletion, publisher and policy requirements are approved. |
| UX-01 | Medium | Bundle/accessibility | Partial | Investigate 780.70 kB JS chunk using measured code splitting; test responsive, keyboard and accessibility paths. |

## Latest local verification

- Feature branch audit fixes: full backend suite passed on 2026-12-26, with App Ecosystem/security/external-order focused regressions included.
- Frontend: 10 tests passed; TypeScript and Vite production build passed on the feature branch.
- Fresh SQLite migration upgrade reached single head `667daf571701`; `alembic check` reported no new upgrade operations.
- Adversarial security fixes locally verified: weak/missing production JWT secrets are rejected; external-order replay, timestamp-modified replay and out-of-order events are regression-tested; later-to-earlier order/payment state changes are blocked; suspended/rejected apps lose active installations and webhook dispatch; app webhook URLs require a signing secret.
- Executable adversarial evidence: external-order duplicate/concurrent replay, delayed/reordered/timestamp-modified events, terminal/payment state regression, suspended app execution-time checks and unsigned app webhook blocking are covered by 110 locally collected backend tests.
- Backend: full test suite passed; 104 test cases were collected and exercised; one Starlette/httpx `TestClient` deprecation warning.
- Vite advisory: 780.70 kB minified main JavaScript chunk.
- PostgreSQL, browser E2E, production deployment, live providers, backups/restores and egress topology are not verified.

Update this table when a task actually changes status, with test names/results and any still-blocked acceptance conditions. Do not mark a task done from code presence alone.
