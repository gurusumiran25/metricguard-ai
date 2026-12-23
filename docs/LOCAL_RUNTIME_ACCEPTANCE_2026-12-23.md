# Local runtime acceptance — 2026-12-23

## Environment
- Docker Compose local stack on Windows.
- PostgreSQL, FastAPI, Dagster and Streamlit containers started.
- MetricGuard Streamlit host port is 8502 to avoid the user's separate project already using port 8501.
- FastAPI health endpoint returned healthy.

## Clean-batch path
- Generated deterministic clean batch for 2026-12-23, seed 42, 120 sessions.
- Generated 72 orders; generator reported SHA-256 `3424c4ac59164bc2452bafca2626208b3146b216d54e458a9b97b6c555a366bc`.
- Ingestion returned status loaded, batch_id 1.
- Loaded row counts: products 12, customers 120, orders 72, payments 72, refunds 6, web_events 385 (667 rows total).
- `dbt debug`: all checks passed, including PostgreSQL connection.
- `dbt build`: 6 staging views, 6 Gold tables, 22 data tests; PASS=34, WARN=0, ERROR=0.

## Quality and fault evaluation
Command: `docker compose exec api python scripts/run_fault_scenarios.py`

Observed:
- Duplicate-order rejection passed before database write.
- dbt rebuild inside the evaluation passed: PASS=34, WARN=0, ERROR=0.
- Clean baseline: Healthy, trust score 100/100, zero failed checks.
- Seeded fault scenarios detected: 14/14 (100% within this deterministic scenario suite).
- Negative payments, refund overages, unknown product/customer, late batch, missing payments, row-count drop, invalid timestamp, unexpected category, schema drift, payment/order reconciliation mismatch, changed KPI definition and inflated join were detected.
- Scope limitation: deterministic seeded scenarios only; not a production false-positive, precision/recall or detection-latency study.

## Remaining acceptance gates
- Visually inspect the Streamlit pages and verify live KPI, quality and incident views.
- Verify incident persistence and acknowledge/resolve lifecycle in the running dashboard.
- Enable the Dagster schedule and observe an automatically triggered 08:07 Asia/Kolkata tick; a manual run is not sufficient.
- Live OpenAI-backed response requires a user-configured API key.
- Power BI PBIX authoring, refresh and publishing remain pending.
- Hosted deployment and production hardening remain pending.

This record documents local runtime evidence only. It does not claim the remaining acceptance gates are complete.
