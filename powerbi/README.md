# Power BI starter assets

This folder contains reusable source assets for authoring the MetricGuard AI report in Power BI Desktop. It is not a PBIX/PBIP file and does not claim that a report has been rendered, refreshed or published.

## Files

- `MetricGuard_Queries.m` — Power Query M section source pack for all nine governed PostgreSQL tables/views. Use each `shared` query expression as the definition of a separate blank query in Power BI Desktop; the `.m` section file itself is a source reference, not a PBIX import. Configure credentials through Power BI's credential manager.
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

## Automated source reconciliation

After the dbt build and quality evaluation, run the read-only validator from the repository root:

```bash
python scripts/validate_powerbi_sources.py --batch-id 1
```

Replace `1` with the selected `ops.ingestion_batches.batch_id`. The command exits non-zero if the KPI mart is not one row per batch, net revenue does not reconcile to successful payments less refunds, category/city totals do not reconcile to the KPI mart, dimension keys are duplicated, or the latest quality evaluation counts do not match its check rows. It also reports incident lifecycle counts. This validates PostgreSQL source data; it does not replace a refresh and visual reconciliation inside Power BI Desktop.

## Model cautions

- `mart_daily_kpis` is one row per batch. KPI measures iterate over selected batch IDs and use the batch-level maximum to avoid multiplying totals.
- Trust score is intentionally blank unless exactly one batch is selected; averaging trust scores across unrelated batches would be misleading.
- Keep the batch selector visible and make non-Healthy trust states conspicuous.
- Incident status is an operational lifecycle; Power BI is a read-only reporting surface. Mutations remain in Streamlit/API.
