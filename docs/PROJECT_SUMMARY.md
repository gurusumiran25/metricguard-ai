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
The command centre includes batch selection, executive KPI overview, business-performance breakdowns, quality/trust results, incident operations and an AI copilot interface. Browser-level visual acceptance remains a separate task from the passing automated smoke test.

### Power BI
PostgreSQL Gold marts and quality/incident tables are documented for a four-page report: Executive Overview, Sales Performance, Data Trust and Incident Operations. The repository contains connection guidance, model relationships, DAX measures and validation instructions. A PBIX has not yet been authored or published.

### AI copilot
The copilot constructs a bounded evidence pack containing the selected batch, KPI values and quality checks. Without an API key, it returns a deterministic evidence summary. With a user-supplied OpenAI key, it can use the configured Responses API model. Live provider behaviour has not yet been verified with credentials.

## 6. Orchestration and automation

Dagster defines the daily pipeline:
1. Generate a batch for the India business date.
2. Ingest the batch transactionally.
3. Run dbt build.
4. Evaluate data quality and trust.
5. Optionally send a webhook summary.

The schedule is defined for 08:07 Asia/Kolkata. Retry policies and a date-scoped backfill environment variable are implemented. A schedule definition and successful CI import do not prove that a persistent daemon has triggered a real scheduled run; that operational acceptance is still required.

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

Use the GitHub Actions history as the source of truth:
- [Run #96](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51101509071) — successful full integration workflow including updated Streamlit smoke tests.
- [Run #97](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51106275254) — successful status-documentation CI.
- [Run #98](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51107315573), [#99](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51107340971) and [#100](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51107352638) — fault-evaluation artifact changes; check their final conclusions before treating the artifact path as verified.

A seeded fault-suite detection percentage is a test-suite result, not a production detection rate. The project has not yet measured false positives, detection latency, recovery time, throughput or production availability.

## 9. Verified fault evaluation and security boundary

The CI artifact from run #100 was downloaded and inspected:
- Clean baseline: Healthy, trust score 100/100, zero failed checks.
- Seeded fault scenarios: 14 tested, 14 expected check keys detected (100% within this deterministic test set).
- Duplicate-order ingestion was rejected.
- This result does not establish production precision/recall, false-positive rate, detection latency, throughput or reliability.

The current API includes incident state-changing endpoints without an authentication layer. Treat the API/dashboard as local-demo-only until access control, HTTPS, rate limiting, secret handling, private database/orchestration networking and monitoring are added and verified.

## 10. Remaining acceptance gates## 9. Remaining acceptance gates

1. Complete the latest CI run and download/inspect the archived fault-evaluation JSON.
2. Start the complete Docker Compose stack and visually inspect all Streamlit pages in a browser.
3. Enable Dagster and verify a manual run plus an automatically triggered 08:07 Asia/Kolkata schedule run.
4. Decide on a hosting provider, configure managed secrets and deploy the API/dashboard with authentication, HTTPS, backups and monitoring. The current Compose stack is a local demo, not a public production deployment.
5. If desired, configure an OpenAI key outside Git and validate live copilot responses against the evidence pack.
6. Build and validate the PBIX in Power BI Desktop; configure gateway/cloud refresh only if a hosted database is available.
7. Capture screenshots, a demo walkthrough and a case study; publish only after reviewing the evidence and removing local-only credentials/configuration.

## 10. Run locally

See [DEPLOYMENT_RUNBOOK.md](DEPLOYMENT_RUNBOOK.md) for the complete local stack, generation/ingestion, dbt, fault scenario, Dagster, copilot and Power BI acceptance steps. Start with Docker Desktop and the environment template; keep the database and orchestration UI private.

## 11. Completion rule

A code path is not the same as an operational deployment. Mark a task complete only when its acceptance check has actually run and the evidence is recorded. Do not claim a live schedule, hosted deployment, PBIX, live OpenAI integration or production metric without the corresponding real-world verification.
