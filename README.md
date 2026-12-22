# MetricGuard AI — Autonomous Data Trust & Analytics Copilot

A synthetic-data portfolio platform that generates commerce data, validates it, models governed KPIs, detects anomalies, tracks incidents, and answers business questions with evidence.

> Portfolio demo only. Uses synthetic data; it is not connected to real customer systems.

## Architecture

Synthetic generator → PostgreSQL raw and operations layers → dbt staging and Gold models → quality and trust evaluation → evidence-backed incidents → FastAPI read-only tools → Streamlit command centre / Power BI → evidence-grounded AI copilot.

Dagster defines the daily orchestration schedule (08:07 Asia/Kolkata). GitHub Actions validates Python, PostgreSQL ingestion, dbt transformations, trust evaluation and API smoke tests.

## Eight delivery phases

1. Foundation — Python package, deterministic generator, data contracts and fault scenarios.
2. Data generation and storage — PostgreSQL schemas, batch manifests, transactional ingestion and idempotency.
3. Transformation and KPI governance — dbt staging/fact/mart models, KPI dictionary and baseline tests.
4. Quality and trust — persisted quality checks, transparent trust score and Healthy / At Risk / Untrusted states.
5. Incident and impact — evidence-backed incidents, affected-asset mapping, acknowledgement and resolution.
6. BI dashboards — Streamlit command centre; PostgreSQL Gold schema is available for Power BI.
7. AI copilot — read-only FastAPI evidence tools and optional OpenAI Responses API integration.
8. Automation and release — Dagster daily pipeline, CI, evaluation and portfolio packaging.

Implementation details and limitations are tracked in docs/STATUS.md and docs/PHASE_4_5_6_7_8.md. See docs/POWER_BI_SETUP.md for the Power BI model guide. The CI workflow runs scripts/run_fault_scenarios.py to exercise the quality fault catalogue. Features are not considered verified until runtime checks pass.

## Local quick start

Requires Python 3.11+, Docker Desktop and PostgreSQL 16 via Docker Compose.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d postgres
python -m metricguard generate --date 2026-12-22 --scenario clean --seed 42 --output data/generated
python -m metricguard ingest --file data/generated/2026-12-22_clean_seed-42.json
dbt debug --project-dir analytics/dbt --profiles-dir analytics/dbt
dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt
uvicorn metricguard.api:app --reload
```

In another terminal:

```bash
streamlit run streamlit_app.py
```

To start the Dagster development UI:

```bash
dagster dev -f metricguard/orchestration.py
```

## Database configuration

Local defaults: postgresql://metricguard:metricguard_local_dev@localhost:5432/metricguard.

Override with METRICGUARD_DATABASE_URL for Python or METRICGUARD_DB_HOST, METRICGUARD_DB_PORT, METRICGUARD_DB_NAME, METRICGUARD_DB_USER and METRICGUARD_DB_PASSWORD for dbt. The default password is for local development only; change it before exposing PostgreSQL beyond your machine.

The two SQL files in sql/ initialise raw ingestion, trust and incident schemas on a fresh Docker volume. If the volume already existed before the second migration was added, apply sql/002_trust_incident_schema.sql manually.

## Copilot configuration

Set OPENAI_API_KEY in the API process to enable model-generated answers. METRICGUARD_AI_MODEL defaults to gpt-4.1-mini. Without a key, the copilot returns a deterministic evidence summary. It never runs user-provided SQL. Never commit credentials to Git.

## Data safety

All generated records are synthetic. Do not load real customer, payment or personally identifiable information into this demo. Keep PostgreSQL local unless secured with production-grade authentication and network controls.
