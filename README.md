# MetricGuard AI — Autonomous Data Trust & Analytics Copilot

A synthetic-data portfolio platform that generates commerce data, validates it, models governed KPIs, detects anomalies, tracks incidents, and answers business questions with evidence.

> Portfolio demo only. Uses synthetic data; it is not connected to real customer systems.

## Current build status
**Phase 1 — Foundation:** deterministic data contracts, linked commerce journeys, batch identity, initial fault-scenario injection, CLI export, and automated tests.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m metricguard generate --date 2026-12-22 --scenario clean --seed 42 --output data/generated
pytest
```

## Planned architecture
Synthetic generator → PostgreSQL raw layer → dbt staging/Gold models → quality & anomaly checks → trust states/incidents → FastAPI read-only tools → Streamlit command centre / Power BI → evidence-grounded AI copilot.

Dagster will orchestrate the daily run (target 08:07 Asia/Kolkata). GitHub Actions will run CI and deployment checks.

## Project phases
1. Foundation
2. PostgreSQL ingestion
3. dbt analytics models and KPI catalogue
4. Quality checks and trust scoring
5. Incident engine
6. Streamlit and Power BI dashboards
7. Guarded AI copilot
8. Dagster automation, retries and notifications
9. Evaluation and portfolio release

See `docs/PROJECT_PLAN.md` for requirements and `docs/STATUS.md` for session reports.
