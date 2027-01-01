# MetricGuard AI — Portfolio Demo Walkthrough

This guide is the repeatable demonstration script for the eight-phase project. It uses synthetic commerce data only.

## Demo objective

Show the complete path from source data to business metrics, data-trust decisions, incident operations and evidence-backed answers. The central message is:

> A dashboard should not be trusted just because it refreshed. MetricGuard checks the data behind the dashboard, explains the impact, and gives operators an evidence trail.

## Before the demo

1. Install Docker Desktop and Git.
2. Clone the repository and open a terminal in its root.
3. Generate a private local `.env` with independent random database, read API and admin credentials. Do not copy the placeholder template directly or commit the generated file.
4. Start the stack:

   **PowerShell, macOS or Linux**
   ```bash
   python scripts/init_local_env.py
   docker compose up --build -d
   docker compose ps
   ```

   The bootstrap command refuses to overwrite an existing `.env`; use `--force` only when intentionally rotating local credentials. Keep `.env` private.

5. Wait for PostgreSQL and API health checks. Open:
   - Streamlit: http://localhost:8502
   - FastAPI docs: http://localhost:8000/docs
   - Dagster: http://localhost:3000

6. Generate and ingest a reproducible clean batch. Use a date appropriate to the demo:

   ```bash
   docker compose exec api python -m metricguard generate --date 2026-12-23 --scenario clean --seed 42 --sessions 120 --output data/generated
   docker compose exec api python -m metricguard ingest --file data/generated/2026-12-23_clean_seed-42.json
   docker compose exec api dbt build --project-dir analytics/dbt --profiles-dir analytics/dbt
   ```

   If you change the date, use that same date in the generated filename passed to the ingest command. The sample date is illustrative; it is not a live-data dependency.

## Suggested 8-minute narrative

### 1. Problem and architecture — 45 seconds

Explain that analytics failures can originate before a dashboard: incomplete batches, invalid relationships, reconciliation gaps or unexpected KPI movements. Walk through the architecture:

Synthetic generator → PostgreSQL raw/operations → dbt staging and Gold marts → quality/trust evaluation → incidents → FastAPI → Streamlit / Power BI → evidence-grounded copilot.

### 2. Clean business baseline — 90 seconds

Open Streamlit and show the selected batch, executive KPIs, sales breakdowns and data-trust view.

Explain:
- The batch is reproducible because generation uses an explicit seed.
- dbt produces governed reporting models.
- The KPI dictionary documents business definitions.
- A clean evaluation should show a Healthy state when no checks fail.

Do not quote KPI values from an old run; read the values displayed by the current demo batch.

### 3. Introduce a data-quality fault — 90 seconds

Run the fault catalogue from a separate terminal:

```bash
docker compose exec api python scripts/run_fault_scenarios.py
```

Show the resulting evaluation/incident evidence in the dashboard or API. Explain which check failed, its severity, and which data asset is affected. The script exercises deterministic seeded scenarios; it is a demonstration catalogue, not a production monitoring benchmark.

### 4. Incident operations — 75 seconds

Open Incident Operations. Select an open incident, acknowledge it, then resolve it using the dashboard controls. Refresh and verify that the lifecycle state persists.

### 5. Pipeline operations — 45 seconds

Open Pipeline Operations. Explain that the dashboard reads recent Dagster run history and displays run counts, status, timestamps, failed steps and error context. This is an operational audit view: it helps an analyst or operator distinguish a successful refresh from a failed or still-running pipeline. The tab is read-only; it does not launch or mutate pipeline runs. The dashboard regression test and API authorization checks are covered by the full integration workflow. The latest verified main-branch integration run is [MetricGuard CI](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348655882), paired with [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348656429). Both passed after PR #5 was merged.

Explain the distinction:
- A quality check records the technical condition.
- An incident turns a failed condition into an actionable operational record.
- The incident carries evidence, severity and affected-asset context.

### 6. Evidence-backed copilot — 75 seconds

Ask a question that can be answered from the selected batch, for example:

- "Summarise the current batch's data trust status and failed checks."
- "Which KPIs are available for this batch?"
- "What evidence supports the current trust state?"

Without `OPENAI_API_KEY`, the deterministic evidence fallback is expected. With a locally configured key, the live provider can be demonstrated after separately validating it. Never paste API keys into the chat, screenshots or repository.

Do not claim the copilot can answer arbitrary questions about external systems or execute user-provided SQL.

### 7. Automation and engineering evidence — 60 seconds

Open Dagster and explain the daily `metricguard_daily_0807` schedule in the `Asia/Kolkata` timezone. A schedule definition is not proof of a real scheduled execution: only claim automation is operationally verified after observing an automatically triggered run at the scheduled tick.

Show the GitHub Actions workflow and the latest successful full integration run. The latest main-branch MetricGuard CI and Compose Runtime Smoke runs both passed after PR #5. CI passed the full integration job; Runtime Smoke passed Compose startup, API/dashboard readiness, accelerated Dagster daemon-triggered schedule execution, browser acceptance, protected API authentication and cleanup. The mobile browser check covers a 390×844 viewport; the archived screenshot was visually inspected and confirmed all five tabs readable across two rows. State a test count only after checking the live run output.

### 8. Close with boundaries — 45 seconds

Be explicit:
- Data is synthetic.
- CI validates deterministic scenarios, not production detection accuracy.
- The current Compose deployment is local/demo, not public production hosting.
- The accelerated one-minute schedule in CI proves the daemon-trigger mechanism, not that a persistent production runtime has completed its real 08:07 Asia/Kolkata tick.
- Power BI source reconciliation SQL is available at `powerbi/validation_queries.sql`; it must be run against the same batch as the Desktop report. It does not replace PBIX refresh/reconciliation.
- The repository documents the Power BI model and report design; a PBIX is a separate deliverable until one is authored and validated.
- Live OpenAI behaviour and real scheduled execution require their own runtime acceptance checks.

## Demo acceptance checklist

- [ ] Docker Compose services start and report healthy.
- [ ] A clean synthetic batch is generated and ingested.
- [ ] Re-ingesting the same batch is idempotent.
- [ ] dbt build completes and Gold marts are populated.
- [ ] Streamlit pages render and show the selected batch.
- [ ] Fault scenarios produce expected quality failures.
- [ ] Incident acknowledgement and resolution persist after refresh.
- [ ] Copilot answer is grounded in the selected batch; provider mode is identified accurately.
- [ ] Dagster manual run completes.
- [ ] An automatic 08:07 Asia/Kolkata schedule tick is observed (required before claiming scheduled execution is verified).
- [ ] Screenshots are captured with secrets and local-only configuration hidden.
- [ ] Power BI PBIX is built and refreshed (required before claiming the Power BI report is delivered).

## Interview-ready explanation

**What did you build?**  
I built a synthetic-commerce data trust platform that generates data, ingests it transactionally into PostgreSQL, transforms it with dbt, evaluates data quality, calculates an explainable trust state, creates evidence-backed incidents, and exposes governed results through FastAPI and Streamlit with an evidence-grounded copilot.

**What makes it more than a dashboard?**  
It evaluates the reliability of the underlying data before business users rely on the metrics. Failed checks are persisted, mapped to affected assets and surfaced through an incident lifecycle.

**How did you test it?**  
The GitHub Actions integration workflow starts PostgreSQL, runs Python tests, validates ingestion and idempotency, builds dbt models, exercises deterministic fault scenarios, and smoke-tests API and incident behaviour. Quote the current workflow run and test count when presenting.

**What are the limitations?**  
The current evidence is CI and deterministic synthetic testing. Production precision/recall, false-positive rate, detection latency, throughput, availability, hosted operations, live schedule execution and a published Power BI report require separate validation.

## Evidence to capture for the portfolio

Capture your own screenshots after running the stack:
1. Executive KPI overview on a clean batch.
2. Data-trust page showing the clean baseline.
3. A failed quality check and its incident evidence.
4. Incident acknowledged/resolved state.
5. Copilot answer with its provider mode visible.
6. Dagster run details; include a schedule-triggered run only after observing one.
7. GitHub Actions successful full integration workflow.

Do not use fabricated screenshots, real customer data, API tokens, database passwords or unverified production claims.


## Verification reference update — 2026-12-30

For the latest main-branch evidence, use [MetricGuard CI #456](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229283) and [Compose Runtime Smoke #171](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229339); both passed after PR #9 was merged as `438288b50f28458e31a2ca976e170d7469d1c96b`. Older run links in this walkthrough are historical. CI #457, triggered by the subsequent status-documentation update, is queued and is not yet counted as passed.

The Power BI Desktop/PBIX, persistent production-clock schedule tick, physical-device/accessibility review and genuine portfolio demo capture/publication remain external acceptance gates. Optional live OpenAI validation requires a locally configured user key. Do not claim hosted production deployment; none is authorized or verified.


## 2027-01-01 — Latest browser acceptance checkpoint

PR [#18](https://github.com/gurusumiran25/metricguard-ai/pull/18) was squash-merged as `100c6385b0e755d175057cc4de2dafc68652c67e`. Its PR-head CI and Compose Runtime Smoke checks passed, and fresh post-merge [MetricGuard CI](https://github.com/gurusumiran25/metricguard-ai/actions/runs/53100363573) and [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/53100363597) passed on main. The Playwright acceptance test now asserts the Copilot tab is selected at desktop and 390×844 mobile viewports and waits for the tab-indicator transition before screenshot capture. Both screenshots were inspected: the selected label and indicator align, and all five mobile tab labels remain readable. This is automated browser evidence, not a substitute for physical-device/accessibility review. Power BI Desktop/PBIX validation, persistent real-clock 08:07 Asia/Kolkata schedule observation, optional live OpenAI validation, genuine portfolio demo capture/publication and any authorized hosted deployment remain separate acceptance gates.
