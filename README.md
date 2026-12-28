# MetricGuard AI — Autonomous Data Trust & Analytics Copilot

A synthetic-data portfolio platform that generates commerce data, validates it, models governed KPIs, detects anomalies, tracks incidents, and answers business questions with evidence.

> Portfolio demo only. Uses synthetic data; it is not connected to real customer systems.

## Architecture

Synthetic generator → PostgreSQL raw and operations layers → dbt staging and Gold models → quality and trust evaluation → evidence-backed incidents → FastAPI read-only tools → Streamlit command centre / Power BI → evidence-grounded AI copilot.

Dagster defines an auto-starting daily orchestration schedule (08:07 Asia/Kolkata); the daemon must remain running for scheduled execution. GitHub Actions has verified automatic daemon-triggered execution in the Compose stack using an accelerated, CI-only one-minute cron override. The real production-clock 08:07 tick still requires observation in a persistent runtime.

## Eight delivery phases

1. Foundation — Python package, deterministic generator, data contracts and fault scenarios.
2. Data generation and storage — PostgreSQL schemas, batch manifests, transactional ingestion and idempotency.
3. Transformation and KPI governance — dbt staging/fact/mart models, KPI dictionary and baseline tests.
4. Quality and trust — persisted quality checks, transparent trust score and Healthy / At Risk / Untrusted states.
5. Incident and impact — evidence-backed incidents, affected-asset mapping, acknowledgement and resolution.
6. BI dashboards — Streamlit command centre and an authored four-page Power BI PBIP report (Desktop validation pending).
7. AI copilot — read-only FastAPI evidence tools and optional OpenAI Responses API integration.
8. Automation and release — Dagster daily pipeline, CI, evaluation and portfolio packaging.

Follow the [portfolio demo walkthrough](docs/DEMO_WALKTHROUGH.md) to run an interview-ready demonstration. Read [the complete project summary](docs/PROJECT_SUMMARY.md) for architecture, phase status, verification evidence and remaining acceptance gates. Implementation details and limitations are tracked in docs/STATUS.md and docs/PHASE_4_5_6_7_8.md. See docs/DEPLOYMENT_RUNBOOK.md for local deployment and acceptance checks, docs/POWER_BI_SETUP.md for the connection guide, and docs/POWER_BI_REPORT_SPEC.md for the report model, DAX measures and page-by-page build specification. The CI workflow runs scripts/run_fault_scenarios.py to exercise the quality fault catalogue. Features are not considered verified until runtime checks pass.

## Local quick start

Requires Python 3.11+, Docker Desktop and PostgreSQL 16 via Docker Compose.

Generate a private local environment file first. The script creates separate random database, read API and admin credentials; it does not print them and refuses to overwrite an existing `.env`.

```bash
python scripts/init_local_env.py
docker compose up --build -d
docker compose ps
```

On Windows PowerShell:

```powershell
python .\\scripts\\init_local_env.py
docker compose up --build -d
docker compose ps
```

Then generate and ingest a clean synthetic batch and build the governed models:

```bash
docker compose exec api python -m metricguard generate --date 2026-12-27 --scenario clean --seed 42 --output data/generated
docker compose exec api python -m metricguard ingest --file data/generated/2026-12-27_clean_seed-42.json
docker compose exec api dbt debug --project-dir analytics/dbt --profiles-dir analytics/dbt
docker compose exec api dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt
```

Keep the generated `.env` private and never commit it. Use `python scripts/init_local_env.py --force` only when intentionally rotating the local credentials.

The Streamlit command centre includes Business Performance, Data Trust, Incident Operations, Pipeline Operations (recent Dagster run outcomes and failure context), and the AI Copilot. Pipeline history is read-only and uses the protected API read token. The application endpoints are available after Compose starts:
- Streamlit command centre: http://localhost:8502
- FastAPI docs: http://localhost:8000/docs
- Dagster UI: http://localhost:3000

The `metricguard_daily_0807` schedule defaults to RUNNING and is configured for 08:07 Asia/Kolkata. The Dagster daemon must remain running for automatic execution. CI has verified the daemon-trigger mechanism with a one-minute test schedule and a successful database-recorded run; the production-clock 08:07 tick still needs observation in a persistent deployment. To backfill a date, set `METRICGUARD_BUSINESS_DATE` in the Dagster service environment before launching the run. The webhook notifier is optional and uses `METRICGUARD_ALERT_WEBHOOK_URL`.

## Database configuration

Docker Compose requires `POSTGRES_PASSWORD` and the bootstrap utility generates it automatically in the private `.env` file. The same value is used by PostgreSQL and the application/dbt connection settings. Read and admin API tokens are generated independently. Do not rely on a committed or hard-coded database password.

Override `METRICGUARD_DATABASE_URL` for Python or `METRICGUARD_DB_HOST`, `METRICGUARD_DB_PORT`, `METRICGUARD_DB_NAME`, `METRICGUARD_DB_USER` and `METRICGUARD_DB_PASSWORD` for dbt only when configuring a deliberate local or hosted environment. Keep secrets in a local ignored `.env` file or managed secret store.

The two SQL files in sql/ initialise raw ingestion, trust and incident schemas on a fresh Docker volume. If the volume already existed before the second migration was added, apply sql/002_trust_incident_schema.sql manually.

## Copilot configuration

Set `OPENAI_API_KEY` in the API process to enable model-generated answers. `METRICGUARD_AI_MODEL` defaults to gpt-4.1-mini. Without a key, the copilot returns a deterministic evidence summary. It never runs user-provided SQL. Never commit credentials to Git.

## Data safety

All generated records are synthetic. Do not load real customer, payment or personally identifiable information into this demo. Keep PostgreSQL local unless secured with production-grade authentication and network controls.

## Security

See [Security model and deployment gate](docs/SECURITY.md) for API bearer-token configuration, local setup and production deployment requirements.

## Power BI report project

The repository now contains an authored, source-controlled [Power BI PBIP project](powerbi/MetricGuard_AI.pbip) with a nine-table semantic model, nine PostgreSQL M partitions, 14+ DAX measures, eight relationships, four report pages and 15 data-bound visual definitions. The project structure and field projections are validated in CI. It is not yet a Power BI Desktop-validated PBIX: opening the project, configuring local PostgreSQL credentials, refreshing all tables, rendering all pages and reconciling KPIs remain acceptance checks. See the [Power BI project guide](powerbi/README.md) and [four-page report specification](docs/POWER_BI_REPORT_SPEC.md).

## Portfolio case study

See [docs/CASE_STUDY.md](docs/CASE_STUDY.md) for the business problem, architecture, implementation decisions, verified CI evidence, current limitations and a two-minute interview explanation.

## Agile delivery and user stories

See the [Jira-style Agile delivery plan](docs/AGILE_DELIVERY_PLAN.md) for the product goal, personas, prioritized epics, user stories, acceptance criteria, proposed sprint sequence and Definition of Done. This is portfolio planning documentation, not a claim of historical Jira usage or completed Scrum ceremonies.

## License

The original project code in this repository is licensed under the [MIT License](LICENSE). This license does not automatically apply to third-party dependencies, external datasets, trademarks, or other materials that may be referenced; those remain subject to their respective licenses and terms.
