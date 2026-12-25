# MetricGuard AI — Portfolio Case Study

## At a glance

**MetricGuard AI** is a synthetic-commerce data reliability platform that checks whether analytics data is trustworthy before business users rely on dashboard KPIs.

- **Problem addressed:** a dashboard can refresh successfully while its upstream data is incomplete, inconsistent or misleading.
- **Solution:** combine ingestion validation, dbt transformations, quality checks, trust scoring, incident evidence, pipeline run history and a grounded analytics copilot.
- **Primary users:** analytics engineers, BI developers, data analysts and data operations teams.
- **Data safety:** all project records are generated synthetic data; no real customer/payment data is used.

## The business problem

Traditional reporting workflows often focus on whether a report refreshed. That does not prove that the underlying data is complete or reconciled. Missing payment files, unexpected schema changes, invalid references, excessive refunds or sudden row-count drops can quietly distort KPIs.

The project treats data trust as part of the analytics product rather than a separate manual checklist.

## What the platform does

1. Generates reproducible batches of synthetic products, customers, orders, payments, refunds and web events.
2. Validates batch contracts and identifiers before loading.
3. Ingests records transactionally into PostgreSQL and supports idempotent reruns.
4. Uses dbt to create typed staging models, fact tables and Gold KPI/category/city marts.
5. Evaluates quality rules and calculates an explainable 0–100 trust score with Healthy, At Risk and Untrusted states.
6. Creates evidence-backed incidents with severity, affected assets and open/acknowledged/resolved lifecycle.
7. Exposes governed data through token-protected FastAPI endpoints.
8. Presents business performance, trust, incidents, pipeline run outcomes and a copilot in Streamlit.
9. Orchestrates the daily generate → ingest → dbt → evaluate workflow with Dagster and optional webhook notifications.

## Architecture

```text
Synthetic source batches
        |
        v
Validation + manifest + content hash
        |
        v
PostgreSQL raw / ops
        |
        v
dbt staging -> facts -> Gold marts
        |
        +-------------------------------+
        |                               |
        v                               v
Quality evaluation                 Dagster run history
        |                               |
        v                               |
Trust score + incidents                 |
        |                               |
        +---------------+---------------+
                        |
                        v
                 FastAPI (read/admin tokens)
                        |
             +----------+-----------+
             |                      |
             v                      v
       Streamlit command       Power BI model
       centre + copilot        (starter assets)
```

## Business and data-quality decisions

- **Batch is the analysis boundary.** Each generated batch has a reproducible identity and business date. Clean and faulted scenarios should not be silently combined.
- **KPI totals use governed marts.** Payment and refund facts are aggregated independently before joining into the daily KPI mart, avoiding amount multiplication from one-to-many joins.
- **Trust is explicit.** Critical failures force Untrusted; warning failures can produce At Risk. The score is accompanied by failed checks and evidence rather than presented alone.
- **Incidents are actionable records.** A failed check is linked to severity, affected assets and lifecycle state.
- **The copilot is evidence-bounded.** It receives a controlled evidence pack and does not execute user-provided SQL. Without an OpenAI key, the deterministic evidence fallback is used.
- **Pipeline history is distinct from data trust.** A successful orchestration run does not automatically mean all data-quality checks passed; the dashboard shows run outcomes separately from trust evaluations.

## Technology

| Layer | Tools |
|---|---|
| Data generation and contracts | Python, typed validation, deterministic seeds |
| Storage and ingestion | PostgreSQL, transactional/idempotent ingestion |
| Transformation | dbt Core, PostgreSQL adapter, SQL |
| Quality and incidents | Python rule engine, PostgreSQL persistence |
| API | FastAPI, bearer-token read/admin boundary |
| Dashboard | Streamlit, pandas |
| Orchestration | Dagster, daily Asia/Kolkata schedule |
| BI handoff | Power BI model specification, DAX starter measures, theme JSON |
| Engineering quality | pytest, Docker Compose, GitHub Actions |

## Verification evidence

The latest code-changing integration verification is [GitHub Actions run #231](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51781830903), which completed successfully after the API health-contract and webhook-log-redaction changes. The subsequent documentation-only [run #232](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51782462844) also passed, confirming the current documentation commit still satisfies the full workflow.

Run #231 passed all 21 workflow steps. The test count is intentionally omitted here because the run summary available for this release checkpoint did not expose the pytest result line.

Verified in run #231:

- PostgreSQL schema initialization and deterministic batch generation.
- Transactional ingestion and idempotent rerun.
- dbt connection, staging/Gold build and tests.
- Clean and seeded fault-injection scenarios.
- API liveness and database-readiness smoke checks, trust, evidence-fallback copilot and incident lifecycle checks.
- Docker Compose validation and Docker image build.
- Pipeline Operations dashboard regression coverage.
- Webhook failure-log redaction regression: secret-bearing URL and exception details are not emitted in logs.

The deterministic evaluation artifact recorded a Healthy clean baseline at 100/100 with zero failed checks, and detected 14 of 14 seeded fault scenarios using their expected check keys. This is a test-suite result only; it is not production detection accuracy, precision/recall or a false-positive benchmark.

## Current limitations — stated honestly

- The project is a local demo stack, not a public production deployment.
- Browser-level visual acceptance of the local Streamlit stack remains outstanding.
- The Dagster schedule definition is CI-tested, but a real daemon-triggered 08:07 Asia/Kolkata tick has not yet been observed.
- Power BI authoring inputs exist (DAX measures, theme and build guide), but a PBIX has not yet been authored, rendered, refreshed or reconciled in Power BI Desktop.
- The copilot's deterministic evidence fallback is verified; a live OpenAI-backed response has not been validated with a configured key.
- The API's shared read/admin tokens are a basic access boundary, not enterprise identity/RBAC.
- Hosted deployment, gateway refresh, monitoring, backup/restore and production operations are not claimed.

## Two-minute interview explanation

> MetricGuard AI is a data trust layer built upstream of BI dashboards. It generates reproducible commerce batches, validates and ingests them into PostgreSQL, transforms them with dbt, and checks whether the resulting data is reliable. When a quality rule fails, it calculates a trust state and creates an evidence-backed incident. FastAPI exposes governed data, while Streamlit gives analysts business KPIs, quality status, incident operations and pipeline history. The copilot answers from a controlled evidence pack instead of generating arbitrary SQL. I also added CI integration coverage for the database, dbt, fault scenarios and application smoke tests.

## Repository

Source code, setup and implementation history: [gurusumiran25/metricguard-ai](https://github.com/gurusumiran25/metricguard-ai)

For a live demo, follow [the demo walkthrough](DEMO_WALKTHROUGH.md) and use only synthetic data. Do not describe the pending acceptance gates above as completed.
