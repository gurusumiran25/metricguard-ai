# Security model and deployment gate

## API authentication
All data, KPI, quality-read and copilot routes require the read-only `METRICGUARD_API_TOKEN` Bearer credential. State-changing quality evaluation and incident acknowledgement/resolution routes require the separate `METRICGUARD_ADMIN_TOKEN` credential. The two unauthenticated application routes are `GET /health` (database readiness) and `GET /health/live` (process liveness); both are intended for health monitoring only.

Configure both `METRICGUARD_API_TOKEN` and `METRICGUARD_ADMIN_TOKEN` as different long, randomly generated secrets (at least 32 random bytes each) in the runtime environment. The API rejects either token when its configured value is shorter than 43 URL-safe characters, matching the minimum encoded length of 32 random bytes. The API rejects admin access if either credential is missing or if both credentials are identical. The dashboard uses the admin token only for quality evaluation and incident mutations. The Streamlit dashboard forwards the token to FastAPI using the Authorization header. Do not put the token in source control, screenshots, URLs, browser-visible query strings or logs.

For local development:
1. Copy `.env.example` to `.env`.
2. Replace both `METRICGUARD_API_TOKEN` and `METRICGUARD_ADMIN_TOKEN` with different random secrets (at least 32 random bytes each).
3. Set a unique `POSTGRES_PASSWORD`; do not retain the sample development password.
4. Run `docker compose up --build`.

The Compose file fails closed if either API credential is missing. GitHub Actions uses disposable CI-only tokens; they are not deployment credentials.

## Authorization boundary
The current model uses two shared bearer secrets: a read credential and an admin credential for state-changing operations. This enforces a basic read/admin boundary but does not provide individual identities, tenant isolation, per-user audit trails, fine-grained roles, or automated token rotation. Do not represent this as enterprise RBAC.

## Before public deployment
- Terminate HTTPS at a trusted reverse proxy or managed platform.
- Keep PostgreSQL and the Dagster control UI on private networks; do not expose their ports publicly.
- Store API, database, OpenAI and webhook secrets in the hosting provider's secret manager.
- Add rate limiting and request-size limits at the ingress layer.
- Restrict CORS to known dashboard origins if browser-based clients are introduced.
- Add structured audit logs, monitoring, backups and a tested restore procedure.
- Rotate both API credentials and database credentials before production use.
- Use a managed identity/OIDC or a proper identity provider if multiple users or roles are required.

## Verification
`tests/test_api_security.py` checks public readiness and liveness health routes, missing credentials, invalid credentials, valid credentials, read/admin separation, rejection of identical read/admin credentials, and fail-closed behaviour when server credentials are not configured. The CI workflow runs these tests as part of pytest.

This control is a baseline for a controlled portfolio demo, not a complete production security certification.
