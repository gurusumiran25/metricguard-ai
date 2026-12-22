# MetricGuard AI — Autonomous Data Trust & Analytics Copilot

A synthetic-data portfolio platform that generates commerce data, validates it, models governed KPIs, detects anomalies, tracks incidents, and answers business questions with evidence.

> Portfolio demo only. Uses synthetic data; it is not connected to real customer systems.

## Current build status
**Phase 3 — dbt transformation foundation:** six typed staging views, batch-aware Gold fact and KPI marts, KPI dictionary, baseline dbt tests, and CI project-parse validation. PostgreSQL ingestion from Phase 2 remains the upstream data source.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d
python -m metricguard generate --date 2026-12-22 --scenario clean --seed 42 --output data/generated
python -m metricguard ingest --file data/generated/2026-12-22_clean_seed-42.json
dbt debug --project-dir analytics/dbt --profiles-dir analytics/dbt
dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt
pytest -q
```

Default local database URL: `postgresql://metricguard:metricguard_local_dev@localhost:5432/metricguard`. Override it with `METRICGUARD_DATABASE_URL` or the ingest command's `--database-url` option. dbt connection variables are documented in `docs/PHASE_3_TRANSFORMATION.md`. Change the local password before exposing PostgreSQL beyond your machine.

## Ingestion behaviour
A batch is identified by `(business_date, scenario, seed)`. Re-ingesting the same identity and content hash is a no-op. Re-ingesting the same identity with a different hash atomically replaces its raw records. All six domains are loaded in one database transaction. Duplicate IDs within a domain are rejected before writing.

## Planned architecture
Synthetic generator → PostgreSQL raw layer → dbt staging/Gold models → quality & anomaly checks → trust states/incidents → FastAPI read-only tools → Streamlit command centre / Power BI → evidence-grounded AI copilot.

Dagster will orchestrate the daily run (target 08:07 Asia/Kolkata). GitHub Actions will run CI and deployment checks.

## Project phases
1. Foundation
2. Data generation and PostgreSQL storage
3. dbt transformation and governed KPI models
4. Quality and trust engine
5. Incident and impact engine
6. BI dashboards
7. Evidence-grounded AI copilot
8. Automation, evaluation and portfolio release

See `docs/PROJECT_PLAN.md`, `docs/KPI_DICTIONARY.md`, `docs/PHASE_3_TRANSFORMATION.md` and `docs/STATUS.md` for details.
