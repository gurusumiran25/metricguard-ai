# MetricGuard AI — Complete Project Summary

## 1. Product purpose

MetricGuard AI is a portfolio-grade, synthetic-commerce data reliability platform. It demonstrates how a modern analytics platform can generate business data, ingest it safely, transform it into governed metrics, detect data-quality failures, calculate an explainable trust score, open evidence-backed incidents, expose analytics through an API and dashboard, and answer questions from a controlled evidence pack.

It is an engineering demonstration using synthetic records. It is not connected to real customer systems and must not be loaded with real personal, payment or customer information.

## 2. End-to-end architecture

```text
Deterministic synthetic data generator
        |
        v
Batch manifest + domain validation + content hash
        |
        v
PostgreSQL raw / ops schemas
        |
        v
dbt staging views -> fact models -> Gold KPI marts
        |
        v
Quality checks -> trust score/state -> persisted evaluation
        |
        v
Evidence-backed incidents + affected assets
        |
        +--------------------+
        |                    |
        v                    v
FastAPI read-only API   Dagster orchestration
        |
        +--------------------+
        |                    |
        v                    v
Streamlit command centre  Optional Power BI report
        |
        v
Evidence-grounded AI copilot
(optional OpenAI provider; deterministic fallback without key)
```

## 3. Data domains and storage

The generator produces synthetic products, customers, orders, payments, refunds and web/app events. PostgreSQL separates raw source records and ingestion operations from quality evaluations and incidents. The ingestion path validates batch structure, uses a transaction, tracks a batch manifest and supports idempotent re-ingestion for the same batch identity/content.

dbt turns JSONB source records into typed staging models, order/payment/refund facts and Gold marts for daily KPIs, category sales and city sales. The KPI dictionary defines business semantics including revenue, cancellation, refunds, payment outcomes, conversion and batch/date boundaries.

## 4. Quality, trust and incident handling

The quality evaluator checks missing payment data, invalid amounts, payment/order reconciliation, excessive refunds, unknown product/customer references, invalid timestamps, schema drift, unexpected categories, late batches, KPI-definition changes, simulated join-cardinality faults, row-count-drop scenarios and net-revenue reconciliation.

Each evaluation persists its checks and derives a transparent trust score from failed-check severity:
- Healthy: no failed checks.
- At Risk: one or more warning-level failures and no critical failure.
- Untrusted: at least one critical failure.

Failed checks create or update batch-scoped incidents with evidence, severity and affected assets. Repeated open failures are deduplicated. The API supports acknowledgement and resolution.

## 5. Application surfaces

### FastAPI
Read-only endpoints expose health, batch metadata, KPI marts, category/city sales, quality evaluation/results, incident lifecycle and copilot answers. User questions are not converted into arbitrary SQL.

### Streamlit
The command centre includes batch selection, executive KPI overview, business-performance breakdowns, quality/trust results, incident operations, Pipeline Operations and an AI copilot interface. Pipeline Operations reads the protected pipeline-run history endpoint and displays run counts, status, timestamps and failure context. Its dashboard regression test is covered by successful GitHub Actions run #191. Browser-level visual acceptance remains a separate task from the passing automated smoke test.

### Power BI
PostgreSQL Gold marts and quality/incident tables are documented for a four-page report: Executive Overview, Sales Performance, Data Trust and Incident Operations. The repository now includes a starter authoring kit under `powerbi/`: batch-safe DAX measures, a report theme JSON and a build guide. These assets are source inputs only; a PBIX has not yet been authored, rendered, refreshed or published.

### AI copilot
The copilot constructs a bounded evidence pack containing the selected batch, KPI values and quality checks. Without an API key, it returns a deterministic evidence summary. With a user-supplied OpenAI key, it can use the configured Responses API model. Live provider behaviour has not yet been verified with credentials.

## 6. Orchestration and automation

Dagster defines the daily pipeline:
1. Generate a batch for the India business date.
2. Ingest the batch transactionally.
3. Run dbt build.
4. Evaluate data quality and trust.
5. Optionally send a webhook summary.

The schedule is defined for 08:07 Asia/Kolkata and defaults to RUNNING, so it is configured to auto-start when the Dagster daemon and code location are running. Retry policies and a date-scoped backfill environment variable are implemented. CI verifies the schedule configuration, but a persistent daemon-triggered run has not yet been observed.

GitHub Actions runs unit tests and an integration workflow using PostgreSQL and Docker. It checks schema setup, generation, ingestion/idempotency, dbt, quality/fault scenarios, API/copilot and incident lifecycle. The fault-scenario script now writes a JSON evaluation artifact for CI to archive.

## 7. Eight-phase delivery status

| Phase | Scope | Current evidence / boundary |
|---|---|---|
| 1. Foundation | Repository, contracts, generator and scenarios | Implemented; unit/CI covered |
| 2. Data generation and storage | PostgreSQL, manifests, transactional ingestion and idempotency | Implemented; CI integration verified |
| 3. Transformation and KPI governance | dbt staging/facts/Gold marts and KPI dictionary | Implemented; dbt build/tests pass in CI |
| 4. Quality and trust engine | Quality rules, trust score and states | Implemented; seeded fault scenarios run in CI |
| 5. Incident and impact engine | Evidence, affected assets and lifecycle | Implemented; API lifecycle checks pass in CI |
| 6. BI dashboards | Streamlit and Power BI model | Streamlit code/smoke test implemented; visual review and PBIX pending |
| 7. AI analytics copilot | Evidence-grounded API/copilot | Deterministic fallback verified; live OpenAI test pending |
| 8. Automation, evaluation and portfolio release | Dagster, CI, measured evaluation, deployment and demo assets | In progress; CI evidence exists, operational and portfolio acceptance remains |

## 8. Verification evidence

Latest full integration verification: [GitHub Actions run #210](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51773156859) — **success**, on commit `8ee1ff9b1f96053785254c1697c6e3e5a330eb72`. Run #210 completed PostgreSQL startup/schema initialization, pytest, API/Dagster imports, Python compilation and Compose validation, deterministic generation, schema verification, transactional/idempotent ingestion, dbt connection/build/tests, clean and fault-injection scenarios, artifact archival, and quality/API smoke checks. It includes the Pipeline Operations dashboard regression coverage and the Power BI starter-asset regression tests.

Run #210 completed all 21 workflow steps successfully:
- PostgreSQL service startup and schema initialization.
- Python test suite: **49 passed, 2 warnings**.
- API and Dagster definition imports.
- Python compilation, Docker Compose validation and Docker image build.
- Deterministic batch generation, PostgreSQL schema verification, transactional ingestion and idempotent rerun.
- dbt connection validation, staging/Gold build and tests.
- Clean and fault-injection scenarios, archived evaluation artifact, quality evaluation and API smoke checks.

The CI evaluation output reported:
- Clean baseline: Healthy, trust score 100/100, zero failed checks.
- 14 of 14 deterministic seeded fault scenarios detected, with their expected check keys.
- Duplicate-order ingestion rejected.
- Evidence-fallback copilot and incident acknowledgement/resolution smoke checks passed.

The 14/14 result is scoped only to this deterministic seeded scenario suite. It is not a production detection rate and does not measure precision/recall, false positives, detection latency, throughput or availability.

## 9. Current security boundary and application limitations

The API now has two shared Bearer credentials:
- `METRICGUARD_API_TOKEN` protects read-only data, KPI, quality-read and copilot endpoints.
- `METRICGUARD_ADMIN_TOKEN` protects quality evaluation and incident acknowledgement/resolution endpoints.
- `GET /health` remains public for container health checks.
- The Streamlit app uses the read token for reads/copilot and the admin token for state-changing actions.

The latest CI run includes regression coverage for the read/admin boundary and a route-audit test requiring every application route other than `/health` to declare the expected authorization dependency. This is a basic shared-secret boundary, not enterprise RBAC or individual user identity. HTTPS, ingress rate limiting, secret-manager integration, audit trails, network isolation and production monitoring are still required before public deployment.

The repository also includes a recruiter-oriented case study at `docs/CASE_STUDY.md`, covering the business problem, architecture, implementation choices, verified evidence and current limitations.

## 10. Remaining acceptance gates

1. Start the complete Docker Compose stack in a local environment and visually inspect all Streamlit pages.
2. Enable Dagster and verify a real run, then observe an automatically triggered 08:07 Asia/Kolkata schedule tick. CI verifies the schedule definition, not the live daemon.
3. Build and validate the PBIX in Power BI Desktop; configure refresh only when an appropriate hosted database/gateway path exists.
4. Optionally configure an OpenAI key outside Git and validate live provider responses against the evidence pack. The deterministic fallback is what CI currently verifies.
5. If public hosting is pursued, select a provider and configure HTTPS, managed secrets, backups, monitoring and appropriate access controls. The current Compose stack is a local demo, not a production deployment.
6. Capture screenshots, a demo walkthrough and a case study; publish only after reviewing the evidence and removing local-only credentials/configuration.

## 10. Run locally

See [DEPLOYMENT_RUNBOOK.md](DEPLOYMENT_RUNBOOK.md) for the complete local stack, generation/ingestion, dbt, fault scenario, Dagster, copilot and Power BI acceptance steps. Start with Docker Desktop and the environment template; keep the database and orchestration UI private.

## 11. Completion rule

A code path is not the same as an operational deployment. Mark a task complete only when its acceptance check has actually run and the evidence is recorded. Do not claim a live schedule, hosted deployment, PBIX, live OpenAI integration or production metric without the corresponding real-world verification.
