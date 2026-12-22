# Phase 3 — dbt transformation layer

## Architecture
PostgreSQL `raw.source_records` and `ops.ingestion_batches` are declared as dbt sources. Six staging views extract typed columns from JSONB payloads. Gold marts expose order/payment/refund facts and daily, category and city KPI aggregates.

## Run locally
1. Start PostgreSQL with `docker compose up -d postgres`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set connection variables if the local defaults are not being used:
   - `METRICGUARD_DB_HOST`
   - `METRICGUARD_DB_PORT`
   - `METRICGUARD_DB_NAME`
   - `METRICGUARD_DB_USER`
   - `METRICGUARD_DB_PASSWORD`
4. Run `dbt debug --project-dir analytics/dbt --profiles-dir analytics/dbt`.
5. Run `dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt`.

The committed `profiles.yml` uses environment variables and local-development defaults only. Replace the default password for any shared or deployed environment.

## Scope and limitations
- Staging preserves batch identity and scenario.
- Invalid numeric/timestamp strings are converted to null where PostgreSQL input validation permits; Phase 4 owns the corresponding quality evidence and trust impact.
- The schema-drift marker is retained in `stg_orders` as `has_unexpected_order_amount_usd`.
- Unknown product/customer references remain in category/city marts under `UNKNOWN`.
- This phase creates transformation models and baseline dbt tests. It does not yet implement the full quality engine, trust score, incident engine, orchestration, dashboard or copilot.
