# Development status

## Session 01 — Foundation
- Python package, deterministic generator, typed contracts, CLI and initial fault injection.
- Six tests passed in the original starter build before repository bootstrap.

## Session 02 — GitHub and PostgreSQL ingestion foundation
- Verified public repository and write access: `gurusumiran25/metricguard-ai`.
- Committed the Python foundation, project plan, tests and CI workflow to `main`.
- Added PostgreSQL 16 Docker Compose service and initial `raw` and `ops` schemas.
- Added batch manifest tracking and JSONB source-record storage for products, customers, orders, payments, refunds and web events.
- Added pre-ingestion manifest/domain validation, duplicate-ID rejection, transaction-scoped loading, and same-identity/same-hash no-op behaviour.
- Added changed-content replacement for an existing batch identity within one transaction.
- Added `metricguard ingest --file ...` CLI and database validation tests.
- Added psycopg 3 dependency and GitHub Actions pytest workflow.

## Verification and limitations
- The six original generator tests were previously verified in the starter environment.
- Three new database pre-validation tests were committed, but PostgreSQL integration has not yet been run against a live container in this session.
- GitHub Actions results must be checked after the workflow run; no green CI claim is made yet.
- Docker Compose schema initialisation runs on first volume creation. If the schema file changes later, apply migrations explicitly; do not assume an existing volume reruns init scripts.
- The default database password is for local development only.

## Pending
- Run full pytest suite and live PostgreSQL smoke test (clean load, repeat no-op, changed-hash replacement, rollback on invalid batch).
- Add dbt staging and Gold models, KPI definitions and tests.
- Implement quality rules, trust scoring, incidents, dashboards, guarded copilot and Dagster automation.
- Add missing fault representations for changed KPI definition and inflated joins, then measure detection/evaluation results.

## Reporting policy
No feature, automation, performance or detection metric is described as working until it has been executed and verified.
