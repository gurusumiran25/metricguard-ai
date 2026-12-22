# Development status

## Session 01 — Foundation
- Python package, deterministic generator, typed contracts, CLI and initial fault injection.
- Six tests passed in the original starter build before repository bootstrap.

## Session 02 — PostgreSQL ingestion foundation
- Verified public repository and write access: `gurusumiran25/metricguard-ai`.
- Committed the Python foundation, project plan, tests and CI workflow to `main`.
- Added PostgreSQL 16 Docker Compose service and initial `raw` and `ops` schemas.
- Added batch manifest tracking and JSONB source-record storage for products, customers, orders, payments, refunds and web events.
- Added pre-ingestion manifest/domain validation, duplicate-ID rejection, transaction-scoped loading, and same-identity/same-hash no-op behaviour.
- Added changed-content replacement for an existing batch identity within one transaction.
- Added `metricguard ingest --file ...` CLI and database validation tests.
- Added psycopg 3 dependency and GitHub Actions pytest workflow.

## Session 03 — dbt transformation foundation (implementation committed; runtime validation pending)
- Added a dbt Core project using the PostgreSQL adapter and environment-based connection configuration.
- Declared PostgreSQL raw records and ingestion manifests as dbt sources.
- Added six staging views for products, customers, orders, payments, refunds and web events.
- Added typed extraction from JSONB; invalid numeric/timestamp values are represented as null for Phase 4 quality evidence rather than intentionally aborting model SQL.
- Added order, payment and refund fact models plus daily KPI, category-sales and city-sales marts.
- Added baseline schema tests and a net-revenue reconciliation singular test.
- Defined KPI formulas and explicit cancellation, partial-refund, date-boundary and batch-isolation rules in `docs/KPI_DICTIONARY.md`.
- Added local dbt run instructions and CI `dbt parse` validation.

## Verification and limitations
- GitHub Actions run #5 for the preceding Phase 2 commit passed.
- Phase 3 files have been committed to `main`; the new dbt CI parse has not yet completed at the time of this status update.
- A live PostgreSQL integration test has not yet been run in this environment.
- A full `dbt build` against a running PostgreSQL instance remains pending; CI parse validation is not a substitute for database-backed model execution.
- The default database password is for local development only. Docker Compose schema initialisation runs only when the database volume is first created; later schema changes need an explicit migration.

## Pending
- Verify Phase 3 CI run and correct any dbt parse issues.
- Run `dbt debug` and `dbt build` against live PostgreSQL after a clean batch has been ingested; validate clean and faulted scenarios.
- Add the complete quality engine, rule-derived trust scoring, incident engine, dashboards, guarded copilot and Dagster automation.
- Add missing fault representations for changed KPI definition and inflated joins, then measure detection/evaluation results.

## Reporting policy
No feature, automation, performance or detection metric is described as working until it has been executed and verified.
