# Power BI starter assets

This folder contains reusable source assets for authoring the MetricGuard AI report in Power BI Desktop. It is not a PBIX/PBIP file and does not claim that a report has been rendered, refreshed or published.

## Files

- `MetricGuard_Measures.dax` — DAX measure definitions aligned to the current dbt Gold KPI mart and quality/incident schema.
- `MetricGuard_Theme.json` — report theme with a restrained blue/teal palette and explicit good/neutral/bad semantic colors.
- `validation_queries.sql` — source-side SQL checks for KPI grain, net revenue, category/city totals, trust/check counts and incident lifecycle reconciliation.

## Build sequence

1. Start the local Compose stack and load a clean synthetic batch; build dbt and run quality evaluation.
2. In Power BI Desktop, connect to PostgreSQL database `metricguard` and import the tables listed in `docs/POWER_BI_REPORT_SPEC.md`.
3. Rename imported tables to the model names in that specification: `KPI`, `Category Sales`, `City Sales`, `Orders`, `Payments`, `Refunds`, `Evaluations`, `Checks`, `Incidents`.
4. Create the single-direction relationships from the specification. Keep `KPI[batch_id]` on the one side. Do not join payment and refund facts directly into the order fact.
5. Import `MetricGuard_Theme.json` through View → Themes → Browse for themes.
6. Add measures from `MetricGuard_Measures.dax`. Set currency, percentage and count formats as indicated in the file.
7. Build four pages: Executive Overview, Sales Performance, Data Trust and Incident Operations.
8. Validate each selected batch against the corresponding API responses. The validation checklist in `docs/POWER_BI_REPORT_SPEC.md` is the acceptance gate.
9. Save as `MetricGuard_AI.pbix` locally. Do not commit a PBIX containing local credentials or private connection details.

## Model cautions

- `mart_daily_kpis` is one row per batch. KPI measures iterate over selected batch IDs and use the batch-level maximum to avoid multiplying totals.
- Trust score is intentionally blank unless exactly one batch is selected; averaging trust scores across unrelated batches would be misleading.
- Keep the batch selector visible and make non-Healthy trust states conspicuous.
- Incident status is an operational lifecycle; Power BI is a read-only reporting surface. Mutations remain in Streamlit/API.
