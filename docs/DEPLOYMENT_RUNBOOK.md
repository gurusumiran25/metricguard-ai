# MetricGuard AI — Deployment and Acceptance Runbook

This runbook separates what CI has proven from what must be demonstrated in a running environment. Use synthetic data only.

## 1. CI baseline

The full integration workflow validates pytest, PostgreSQL schema initialization, transactional/idempotent ingestion, dbt debug/build/tests, deterministic fault scenarios, API/copilot/incident smoke checks, Python compilation, Docker Compose security validation, secure local environment generation and Docker image build. See the latest successful run linked from the repository Actions page.

A passing CI run does not prove that the application has been deployed or that a real scheduled run has occurred.

## 2. Start the complete local stack

Prerequisites: Docker Desktop, Git, and a terminal.

From the repository root, generate a private local environment file and start the stack:

```bash
python scripts/init_local_env.py
docker compose up --build -d
docker compose ps
```

On Windows PowerShell, the same commands work:

```powershell
python .\scripts\init_local_env.py
docker compose up --build -d
docker compose ps
```

The bootstrap script creates independent random PostgreSQL, read API, and admin credentials, updates the database connection URL consistently, and writes `.env` with owner-only permissions where supported. It does not print the secrets. It refuses to overwrite an existing `.env`; use `--force` only when you intend to rotate and replace the local credentials. Keep `.env` private and never commit it. The database password is generated in URL-safe hexadecimal form.

Wait until PostgreSQL and the API report healthy. Then check:

- Streamlit: http://localhost:8502
- API liveness (process only): http://localhost:8000/health/live
- API readiness (database dependency): http://localhost:8000/health
- FastAPI docs: http://localhost:8000/docs
- Dagster: http://localhost:3000

**Local network exposure:** Docker Compose binds the published PostgreSQL, API, Streamlit and Dagster ports to `127.0.0.1`. They are intended to be reachable from the same computer only, not from other devices on the LAN or the public internet. Do not remove the loopback host binding for a public deployment; instead design a separate reviewed ingress/network configuration.

The two health checks answer different operational questions:
- `/health/live` returns HTTP 200 while the API process is running, even if PostgreSQL is unavailable. Use it for process/container liveness.
- `/health` executes a lightweight database query and returns HTTP 503 if PostgreSQL cannot be reached. Use it for readiness and dependency monitoring.

A live process is not necessarily ready to serve database-backed requests. Check both endpoints when diagnosing an outage.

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

## 5. Dagster automation

The `metricguard_daily_0807` schedule is configured with `DefaultScheduleStatus.RUNNING`; when the Dagster code location and daemon are running, it is intended to start automatically without a manual enable action. It runs daily at 08:07 Asia/Kolkata.

For operational acceptance, keep the Dagster service running across the next scheduled tick and inspect the run history for an automatically created run. A manual launch proves the job path only; it does not prove that the schedule triggered. The Dagster instance home is mounted on the `metricguard_dagster_home` named volume so local instance state can survive container recreation. Stopping the local stack stops scheduling.

The schedule definition and its default-running configuration are unit-tested in CI. A real daemon-triggered run remains pending until observed in a persistent runtime.

## 6. Optional AI and alert credentials

Set these only in the local `.env` file or the deployment provider's secret manager:

- `OPENAI_API_KEY`: enables model-generated copilot responses. Without it, evidence fallback is expected.
- `METRICGUARD_AI_MODEL`: optional model override.
- `METRICGUARD_ALERT_WEBHOOK_URL`: optional outbound alert destination.

Never commit real keys or webhook URLs. After configuring a key, ask a grounded question in the copilot and verify that the response reports the live provider. Do not expose the API or database publicly just to test a key.

## 7. Power BI connection

Follow [POWER_BI_SETUP.md](POWER_BI_SETUP.md) for the Gold marts and model relationships. Connect Power BI Desktop to the PostgreSQL database using a secured network path and a least-privilege read-only account. Do not expose the local PostgreSQL port to the public internet. The PBIX authoring, refresh configuration, and published report are separate deliverables and remain pending.

## 8. API security configuration

The API uses `METRICGUARD_API_TOKEN` for read-only data, KPI, quality-read and copilot endpoints. Quality evaluation and incident acknowledgement/resolution require the separate `METRICGUARD_ADMIN_TOKEN`. The Streamlit dashboard uses the read token for reads and the admin token for state-changing actions. `GET /health` and `GET /health/live` are public for health monitoring. The bootstrap utility generates different long random values for both tokens. This is a basic shared-secret read/admin boundary, not user identity or enterprise RBAC.

## 9. Deployment readiness and security

The current Compose stack is a local development/demo deployment, not a production-ready public hosting configuration. Before any public deployment:

- Use managed secrets and a unique production database password.
- Do not publish PostgreSQL or Dagster's control UI directly to the internet.
- Put public API/dashboard traffic behind HTTPS and appropriate authentication/access controls.
- Configure persistent database backups and restore testing.
- Configure monitoring, log retention, resource limits, and alert routing.
- Separate the public dashboard/API from internal orchestration and database networks.
- Run a clean deployment smoke test and document the deployed URLs.

A real hosted deployment requires a hosting account, project configuration, secrets, and user approval. No hosted deployment is claimed by this repository runbook.
