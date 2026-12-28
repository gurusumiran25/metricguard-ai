# MetricGuard AI — Power BI report build specification

This specification governs the MetricGuard Power BI report. A source-controlled PBIP project now provides the semantic model, four report pages and 15 authored data-bound visual definitions. Desktop rendering, layout review, refresh and KPI reconciliation remain to be completed and accepted.

## 1. Connection and data model

Connect Power BI Desktop to PostgreSQL database `metricguard`. For a hosted environment, use a private network path and a least-privilege read-only database account; do not expose PostgreSQL publicly.

Import these tables/views:

| Model name | Source | Grain | Purpose |
|---|---|---|---|
| KPI | `analytics_gold.mart_daily_kpis` | One row per batch | Executive KPIs and funnel |
| Category Sales | `analytics_gold.mart_sales_by_category` | Batch × category | Category analysis |
| City Sales | `analytics_gold.mart_sales_by_city` | Batch × city | Geography analysis |
| Orders | `analytics_gold.fct_orders` | One row per order | Order detail |
| Payments | `analytics_gold.fct_payments` | One row per payment | Payment detail |
| Refunds | `analytics_gold.fct_refunds` | One row per refund | Refund detail |
| Evaluations | `quality.evaluation_runs` | One row per batch evaluation | Trust score and state |
| Checks | `quality.check_results` | One row per check per evaluation | Quality drill-through |
| Incidents | `incidents.incident_records` | One row per incident | Incident lifecycle |

Use `KPI[batch_id]` as the primary report batch selector. Keep the KPI mart as the source for executive totals. Do not flatten orders, payments and refunds into one many-to-many fact table: that can multiply amounts and inflate totals.

### Relationships

- `KPI[batch_id]` 1 → * `Category Sales[batch_id]`
- `KPI[batch_id]` 1 → * `City Sales[batch_id]`
- `KPI[batch_id]` 1 → * `Orders[batch_id]`
- `KPI[batch_id]` 1 → * `Payments[batch_id]`
- `KPI[batch_id]` 1 → * `Refunds[batch_id]`
- `KPI[batch_id]` 1 → 0..1 `Evaluations[batch_id]`
- `Evaluations[evaluation_id]` 1 → * `Checks[evaluation_id]`
- `KPI[batch_id]` 1 → * `Incidents[batch_id]`

Use single-direction filtering from KPI to child tables. Confirm uniqueness of the one-side keys before creating relationships. If Power BI does not accept the intended one-to-one relationship between KPI and Evaluations, use one-to-many with KPI on the one side.

## 2. DAX measures

Use the canonical definitions in [powerbi/MetricGuard_Measures.dax](../powerbi/MetricGuard_Measures.dax) rather than maintaining a second, divergent copy. Create the measures in the KPI table unless the expression references another model table. KPI measures iterate over selected batch IDs so batch-level totals are not multiplied by detail-table relationships.

The starter file includes:
- Executive and order measures: Net Revenue, Gross Order Value, Orders Placed, Completed Orders, Cancelled Orders, Average Order Value.
- Rate measures: Payment Failure Rate and Session Conversion Rate.
- Trust measures: Trust Score and Trust State. Both intentionally require exactly one selected batch; the score is blank and the state prompts for a single batch when multiple/no batches are selected.
- Quality and operations measures: Failed Quality Checks, Open Incidents, Acknowledged Incidents, Resolved Incidents.
- Sales detail measures: Sales Completed Orders and Sales Gross Order Value, sourced from the Category Sales table.

The trust measures are deliberately guarded by `HASONEVALUE(KPI[batch_id])`. Do not replace this with a simple `MAX(Evaluations[trust_score])` or average across batches: trust is a batch-level assessment, not an additive KPI.

Format revenue and AOV as currency, rates as percentages, counts as whole numbers, and trust score as one decimal place. Refer to the DAX starter file for the exact expressions and formatting notes.

## 3. Report pages

### Page 1 — Executive Overview
- KPI cards: Net Revenue, Gross Order Value, Completed Orders, Average Order Value, Payment Failure Rate, Session Conversion Rate.
- Trend/column view: revenue by business date (if multiple daily batches are loaded).
- Slicers: business date, scenario and batch ID.
- Add a visible warning when selected trust state is not Healthy.

### Page 2 — Sales Performance
- Bar chart: gross order value by category.
- Bar chart/map: gross order value by city (map only if geographic fields are reliably geocoded).
- Detail table: category/city, completed orders and gross order value.
- Drill-through to order detail filtered by batch.

### Page 3 — Data Trust
- Trust score card and trust state.
- Failed checks by severity and check key.
- Table of checks with passed flag, message and observed evidence.
- Evaluation timestamp and batch selector.
- Use conditional formatting to make critical failed checks unmissable; never hide failed checks behind a slicer default.

### Page 4 — Incident Operations
- Open, acknowledged and resolved incident cards.
- Incident table: title, severity, status, first/last seen, affected assets and batch.
- Drill-through to evidence and related quality check.
- Do not imply that Power BI buttons mutate incident status; lifecycle actions remain in the Streamlit/API app.

## 4. Validation checklist

Before calling the report complete:

1. Refresh after dbt build and quality evaluation.
2. Select one batch and reconcile Net Revenue, Orders, AOV, payment failure and conversion against `/kpis/{batch_id}`.
3. Confirm category and city totals match the corresponding API endpoints.
4. Select a faulted batch and verify the trust state and failed checks are visible.
5. Verify incident counts and statuses against `/incidents`.
6. Test multi-batch selections; ensure batch-level KPI measures do not double-count.
7. Save the PBIX and capture screenshots of all four pages.
8. Configure and test a gateway/refresh path only for a hosted environment.

## 5. Completion boundary

The PostgreSQL marts and supporting API are implemented and CI-tested. The source-controlled PBIP scaffold exists, but its visuals, formatting, Desktop open/refresh validation, PBIX export, gateway, scheduled cloud refresh and published report must still be completed and tested in Power BI Desktop / the user's Power BI tenant. This document does not represent those external steps as complete.


## 6. Repository starter assets

The repository now includes an authoring starter kit under [`powerbi/`](../powerbi/):

- [`MetricGuard_Measures.dax`](../powerbi/MetricGuard_Measures.dax) contains batch-safe KPI measures, payment/conversion rates, trust and incident measures. Trust score/state intentionally require one selected batch rather than presenting a misleading cross-batch aggregation.
- [`MetricGuard_Theme.json`](../powerbi/MetricGuard_Theme.json) provides the MetricGuard report palette and semantic status colors.
- [`powerbi/README.md`](../powerbi/README.md) gives the Power BI Desktop import/build sequence and model cautions.

The PBIP now contains the nine-table semantic model, relationships, core batch-safe measures, four report pages and 15 authored data-bound visual definitions. The project has not yet been opened, rendered or refreshed in Power BI Desktop, so the visual definitions still require actual Desktop rendering review and data reconciliation. The external validation checklist above remains mandatory.
