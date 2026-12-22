# Security model and deployment gate

## API authentication

All data, KPI, quality-read and copilot routes require the read-only `METRICGUARD_API_TOKEN` Bearer credential. State-changing quality evaluation and incident acknowledgement/resolution routes require the separate `METRICGUARD_ADMIN_TOKEN` credential. The only unauthenticated application route is `GET /health`, used by container health checks.

Configure `METRICGUARD_API_TOKEN` as a long, randomly generated secret in the runtime environment. The Streamlit dashboard forwards the token to FastAPI using the Authorization header. Do not put the token in source control, screenshots, URLs, browser-visible query strings or logs.

For local development:
1. Copy `.env.example` to `.env`.
2. Replace `METRICGUARD_API_TOKEN` with a unique random secret (at least 32 random bytes).
3. Set a unique `POSTGRES_PASSWORD`; do not retain the sample development password.
4. Run `docker compose up --build`.

The Compose file fails closed if the API token is missing. GitHub Actions uses a disposable CI-only token; it is not a deployment credential.

## Authorization boundary

The current model uses two shared bearer secrets: a read credential and an admin credential for state-changing operations. This enforces a basic read/admin boundary but does not provide individual identities, tenant isolation, per-user audit trails, fine-grained roles, or automated token rotation. Do not represent this as enterprise RBAC.

## Before public deployment

- Terminate HTTPS at a trusted reverse proxy or managed platform.
- Keep PostgreSQL and the Dagster control UI on private networks; do not expose their ports publicly.
- Store API, database, OpenAI and webhook secrets in the hosting provider's secret manager.
- Add rate limiting and request-size limits at the ingress layer.
- Restrict CORS to known dashboard origins if browser-based clients are introduced.
- Add structured audit logs, monitoring, backups and a tested restore procedure.
- Rotate the shared API token and database credentials before production use.
- Use a managed identity/OIDC or a proper identity provider if multiple users or roles are required.

## Verification

`tests/test_api_security.py` checks public health, missing credentials, invalid credentials, valid credentials and fail-closed behaviour when the server token is not configured. The CI workflow runs these tests as part of pytest.

This control is a baseline for a controlled portfolio demo, not a complete production security certification.
