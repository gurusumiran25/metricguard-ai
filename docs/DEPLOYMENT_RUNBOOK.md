# MetricGuard AI — Deployment and Acceptance Runbook

This runbook separates what CI has proven from what must be demonstrated in a running environment. Use synthetic data only.

## 1. CI baseline

The latest full integration workflow passed on 2026-12-23:

- [GitHub Actions run #142](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51381375945) — latest confirmed run on the current documentation baseline.
- [GitHub Actions run #140](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51281366997) — archived fault-evaluation artifact evidence described below.
- Covers pytest, PostgreSQL schema initialization, transactional/idempotent ingestion, dbt debug/build/tests, deterministic fault scenarios, API/copilot/incident smoke checks, Python compilation, Docker Compose validation and Docker image build.
- The run #140 archived evaluation artifact reports a Healthy clean baseline (100/100, zero failed checks), 14/14 seeded fault scenarios detected, and duplicate-order rejection. This is deterministic CI evidence, not production accuracy or latency measurement.

A passing CI run does not prove that the application has been deployed or that a real scheduled run has occurred.

## 2. Start the complete local stack

Prerequisites: Docker Desktop, Git, and a terminal.

From the repository root:

```bash
cp .env.example .env
docker compose up --build -d
docker compose ps
```

On Windows PowerShell, use:

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Wait until PostgreSQL and the API report healthy. Then check:

- Streamlit: http://localhost:8502
- FastAPI health: http://localhost:8000/health
- FastAPI docs: http://localhost:8000/docs
- Dagster: http://localhost:3000

## 3. Generate, ingest, and model a clean batch

Run inside the API container:

```bash
docker compose exec api python -m metricguard generate --date 2026-12-23 --scenario clean --seed 42 --sessions 120 --output data/generated
docker compose exec api python -m metricguard ingest --file data/generated/2026-12-23_clean_seed-42.json
docker compose exec api dbt debug --project-dir analytics/dbt --profiles-dir analytics/dbt
docker compose exec api dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt
```

The first ingestion should load the batch. Repeating the same ingestion command should be a no-op/skip rather than duplicate records.

Open the Streamlit dashboard and verify that the batch appears, KPI values load, category/city views render, and the quality panel shows the clean baseline. Ask the copilot a question about the displayed batch and confirm that its answer includes evidence. Without an OpenAI key, the deterministic evidence fallback is expected.

## 4. Verify incidents and fault detection

Run the deterministic scenario suite:

```bash
docker compose exec api python scripts/run_fault_scenarios.py
```

Confirm the expected fault cases produce quality failures and incidents. In Streamlit, acknowledge an open incident and then resolve it. Check that the status changes persist after refreshing the page.

## 5. Activate and verify Dagster automation

1. Open http://localhost:3000.
2. Find the `metricguard_daily_0807` schedule.
3. Confirm its timezone is Asia/Kolkata and inspect the job before enabling it.
4. Enable the schedule.
5. For an immediate acceptance test, launch the job manually from Dagster. A manual launch proves the job path, not the scheduled trigger.
6. Confirm the run completes and inspect each step: generation, ingestion, dbt build, trust evaluation, and optional alert.
7. To prove the schedule itself, leave the Dagster daemon running across the next 08:07 Asia/Kolkata tick and verify that a run is created automatically.

The schedule is not considered operationally verified until step 7 succeeds. Keep the Dagster service running; stopping the local stack stops scheduling. Dagster's instance home is mounted on the `metricguard_dagster_home` named volume so local instance state can survive container recreation.

## 6. Optional AI and alert credentials

Set these only in the local `.env` file or the deployment provider's secret manager:

- `OPENAI_API_KEY`: enables model-generated copilot responses. Without it, evidence fallback is expected.
- `METRICGUARD_AI_MODEL`: optional model override.
- `METRICGUARD_ALERT_WEBHOOK_URL`: optional outbound alert destination.

Never commit real keys or webhook URLs. After configuring a key, ask a grounded question in the copilot and verify that the response reports the live provider. Do not expose the API or database publicly just to test a key.

## 7. Power BI connection

Follow [POWER_BI_SETUP.md](POWER_BI_SETUP.md) for the Gold marts and model relationships. Connect Power BI Desktop to the PostgreSQL database using a secured network path and a least-privilege read-only account. Do not expose the local PostgreSQL port to the public internet. The PBIX authoring, refresh configuration, and published report are separate deliverables and remain pending.

## 8.1 API security configuration

The API uses `METRICGUARD_API_TOKEN` for read-only data, KPI, quality-read and copilot endpoints. Quality evaluation and incident acknowledgement/resolution require the separate `METRICGUARD_ADMIN_TOKEN`. The Streamlit dashboard uses the read token for reads and the admin token only for state-changing operations. `GET /health` is public for container health checks. Both credentials are required by Docker Compose; use different long random values and never commit them. This is a basic shared-secret read/admin boundary, not user identity or enterprise RBAC.

## 8. Deployment readiness and security

The current Compose stack is a local development/demo deployment, not a production-ready public hosting configuration. Before any public deployment:

- Replace the development database password and use managed secrets.
- Do not publish PostgreSQL or Dagster's control UI directly to the internet.
- Put public API/dashboard traffic behind HTTPS and appropriate authentication/access controls.
- Configure persistent database backups and restore testing.
- Configure monitoring, log retention, resource limits, and alert routing.
- Separate the public dashboard/API from internal orchestration and database networks.
- Run a clean deployment smoke test and document the deployed URLs.

A real hosted deployment requires a hosting account, project configuration, secrets, and user approval. No hosted deployment is claimed by this repository runbook.
