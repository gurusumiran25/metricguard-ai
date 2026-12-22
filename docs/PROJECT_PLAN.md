# Authoritative MetricGuard AI project plan

## Outcome
Automated synthetic commerce data platform: daily generation, PostgreSQL raw ingestion, dbt staging/Gold models, quality and KPI anomaly checks, explainable trust states, evidence-backed incidents, Streamlit command centre, optional Power BI, and guarded AI copilot.

## Data domains and layers
Products, customers, orders, payments, refunds and linked web/app events. Raw source records and batch metadata; typed staging; governed Gold KPI models; operations metadata for runs, checks, incidents, trust and refreshes.

## KPI catalogue
Orders placed/completed/cancelled; gross order value; successful payments; refunds; net revenue (successful payment amount less successful refunds); payment failure rate; average order value; category/city sales; funnel counts/conversion; freshness and quality. Document cancellation, partial-refund and date-boundary rules.

## Quality and trust
Detect late/missing data, null required fields, duplicate IDs, invalid amounts, oversized refunds, unknown references, row-count anomalies, reconciliation mismatches, timestamp errors, unexpected categories, KPI anomalies, definition changes and join inflation. Trust states Healthy, At Risk and Untrusted. Score must be rule-derived. Incidents retain evidence, impacted tables/KPIs/dashboards, severity, timestamps and resolution; deduplicate repeated open failures.

## Copilot
Read-only approved tools: get_kpi, compare_kpi, get_quality_results, get_incident_details, get_last_successful_refresh. Cite metric definition, refresh time, trust state, comparison period and evidence. Flag stale/untrusted data. No unrestricted natural-language SQL.

## Screens
Executive Dashboard; Data Quality Centre; KPI Impact Analysis; Incident Centre; AI Analytics Copilot; Pipeline and Lineage View.

## Stack
Python, PostgreSQL, dbt OSS, Dagster, dbt tests/Pandera/SQL checks, FastAPI/Pydantic, Streamlit, Power BI, structured model tool calling, Docker Compose, GitHub Actions, pytest and Ruff. OpenTelemetry/OpenLineage and PySpark/Databricks only if justified.

## Automation and resilience
Dagster daily target 08:07 Asia/Kolkata; GitHub Actions for CI. Generate → validate manifest/hash → transactional load → dbt → quality/anomaly checks → trust/incidents → dashboard refresh → summary/health/notification. Bounded retries; preserve last successful data; mark stale impacted KPIs; idempotent batch replacement; date-scoped backfills.

## Required fault scenarios
Duplicate orders; missing payment file; late batch; null customer ID; negative payment; refund greater than order; unknown product; schema drift; revenue decrease; row-count drop; reconciliation mismatch; invalid timestamp/timezone; unexpected category; changed KPI definition; inflated join.

## Evaluation and release
Measure run success, freshness, check counts, detection/false-alert rates, detection latency, resolution time, impacted KPIs and evidence-grounded copilot accuracy. Release README, architecture, data/KPI dictionary, clean/faulted demos, screenshots, chatbot evidence, evaluation, video and case study. Report measured results only.

## Eight-phase implementation roadmap
1. **Foundation** — repository, architecture, data contracts, deterministic synthetic generator and initial fault scenarios.
2. **Data generation and storage** — PostgreSQL raw/operations schemas, batch manifests, transactional ingestion and idempotency.
3. **Transformation and KPI governance** — dbt staging and Gold models, fact tables, KPI catalogue, definitions and baseline tests.
4. **Quality and trust engine** — validation rules, freshness, anomalies, reconciliation, explainable trust score and trust states.
5. **Incident and impact engine** — evidence-backed incidents, severity, deduplication, lifecycle and affected KPI/dashboard mapping.
6. **BI dashboards** — Streamlit command centre and optional Power BI reporting across executive, quality, impact, incident and pipeline views.
7. **AI analytics copilot** — FastAPI read-only tools and evidence-grounded conversational answers with trust/refresh context.
8. **Automation, evaluation and portfolio release** — Dagster scheduling, retries/backfills, CI, notifications, measured fault evaluation, deployment and demo/case-study documentation.

The original nine-part blueprint was consolidated into these eight delivery phases; evaluation and portfolio release are included in Phase 8. All detailed product requirements above remain in scope.
