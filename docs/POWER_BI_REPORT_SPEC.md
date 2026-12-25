# MetricGuard AI — Power BI report build specification

This specification turns the existing Gold marts and quality/incident tables into a reproducible Power BI report. It is a build blueprint, not a claim that a PBIX has been authored or published.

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

Create these measures in the KPI table. The source marts already contain batch-level measures; use `SUMX(VALUES(KPI[batch_id]), ...)` to avoid accidental totals across multiple selected batches.

```dax
Net Revenue =
SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[net_revenue])))

Gross Order Value =
SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[gross_order_value])))

Orders Placed =
SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[orders_placed])))

Completed Orders =
SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[completed_orders])))

Average Order Value =
DIVIDE([Gross Order Value], [Completed Orders])

Payment Failure Rate =
DIVIDE(
    SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[failed_payments]))),
    SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[payment_attempts])))
)

Conversion Rate =
DIVIDE(
    SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[purchase_sessions]))),
    SUMX(VALUES(KPI[batch_id]), CALCULATE(MAX(KPI[sessions])))
)

Trust Score =
MAX(Evaluations[trust_score])

Failed Quality Checks =
CALCULATE(COUNTROWS(Checks), Checks[passed] = FALSE())

Open Incidents =
CALCULATE(
    COUNTROWS(Incidents),
    Incidents[status] = "open"
)

Acknowledged Incidents =
CALCULATE(
    COUNTROWS(Incidents),
    Incidents[status] = "acknowledged"
)

Resolved Incidents =
CALCULATE(
    COUNTROWS(Incidents),
    Incidents[status] = "resolved"
)
```

Format revenue and AOV as currency, rates as percentages, counts as whole numbers, and trust score as 0.0. Do not aggregate trust scores across batches as if they were additive.

## 3. Report pages

### Page 1 — Executive Overview
- KPI cards: Net Revenue, Gross Order Value, Completed Orders, Average Order Value, Payment Failure Rate, Conversion Rate.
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

The PostgreSQL marts and supporting API are implemented and CI-tested. The PBIX file, visuals, formatting, gateway, scheduled cloud refresh and published report must still be created and tested in Power BI Desktop / the user's Power BI tenant. This document does not represent those external steps as complete.


## 6. Repository starter assets

The repository now includes an authoring starter kit under [`powerbi/`](../powerbi/):

- [`MetricGuard_Measures.dax`](../powerbi/MetricGuard_Measures.dax) contains batch-safe KPI measures, payment/conversion rates, trust and incident measures. Trust score/state intentionally require one selected batch rather than presenting a misleading cross-batch aggregation.
- [`MetricGuard_Theme.json`](../powerbi/MetricGuard_Theme.json) provides the MetricGuard report palette and semantic status colors.
- [`powerbi/README.md`](../powerbi/README.md) gives the Power BI Desktop import/build sequence and model cautions.

These assets reduce report setup work but are not a PBIX/PBIP and have not been rendered or refreshed in Power BI Desktop. The external validation checklist above remains mandatory.
