# MetricGuard AI — Power BI report project

This folder contains the authored, source-controlled Power BI Project (PBIP) and reusable source assets. The project defines a nine-table semantic model, nine PostgreSQL M partitions, 14+ DAX measures, eight relationships, four report pages and 15 data-bound visual definitions. Its structure and field projections are validated in CI. It is not yet a Power BI Desktop-validated PBIX: it has not been opened, refreshed or visually accepted in Desktop.

## Files

- `MetricGuard_Queries.m` — Power Query M section source pack for all nine governed PostgreSQL tables/views. Use each `shared` query expression as the definition of a separate blank query in Power BI Desktop; the `.m` section file itself is a source reference, not a PBIX import. Configure credentials through Power BI's credential manager.
- `MetricGuard_Measures.dax` — DAX measure definitions aligned to the current dbt Gold KPI mart and quality/incident schema.
- `MetricGuard_Theme.json` — report theme with a restrained blue/teal palette and explicit good/neutral/bad semantic colors.
- `validation_queries.sql` — source-side SQL checks for KPI grain, net revenue, category/city totals, trust/check counts and incident lifecycle reconciliation.

## Build sequence

1. Start the local Compose stack and load a clean synthetic batch; build dbt and run quality evaluation.
2. Open `MetricGuard_AI.pbip` in Power BI Desktop. It references the `MetricGuard_AI.SemanticModel` model and includes four authored report pages with 15 visual definitions.
3. Configure PostgreSQL credentials in Power BI credential manager for `localhost:5432`, database `metricguard`; no credentials are stored in the project.
4. Apply `MetricGuard_Theme.json` through View → Themes → Browse for themes.
5. Review the four authored page layouts against `docs/POWER_BI_REPORT_SPEC.md`; refine presentation only where Desktop rendering reveals a concrete issue. The PBIP already includes 15 data-bound visual definitions.
6. Refresh and reconcile each selected batch against the corresponding API responses. The validation checklist in `docs/POWER_BI_REPORT_SPEC.md` is the acceptance gate.
7. After all nine tables refresh, all four pages render, and KPI values reconcile, save the validated project or export a local PBIX. Do not commit local credentials or private connection details.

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
