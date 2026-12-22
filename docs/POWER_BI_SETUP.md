# Power BI connection guide

MetricGuard exposes governed Gold marts in PostgreSQL schemas analytics_gold and analytics_staging. Connect Power BI Desktop using Get Data → PostgreSQL database.

## Connection
- Server: localhost:5432 (local Docker Compose)
- Database: metricguard
- Data connectivity: Import for the portfolio demo; DirectQuery can be evaluated for larger datasets.
- Credentials: use the local development credentials from your environment; never embed credentials in the PBIX or commit them to Git.

## Recommended tables
- analytics_gold.mart_daily_kpis — executive KPIs, one row per batch.
- analytics_gold.mart_sales_by_category — completed orders and gross order value by category.
- analytics_gold.mart_sales_by_city — completed orders and gross order value by city.
- analytics_gold.fct_orders — order-level facts.
- analytics_gold.fct_payments — payment-level facts.
- analytics_gold.fct_refunds — refund-level facts.
- analytics_staging.stg_products and analytics_staging.stg_customers — dimensions.

## Model relationships
Use batch_id to filter a specific reproducible ingestion batch. Do not join payment and refund facts directly to orders and aggregate their amounts in the same flattened table: multiple payments/refunds can multiply rows. Use the pre-aggregated daily KPI mart for executive totals.

## Suggested report pages
1. Executive Overview — net revenue, completed orders, AOV, payment failure rate, conversion.
2. Sales Breakdown — gross order value and completed orders by category and city.
3. Data Trust — trust score/state, failed checks and last evaluation timestamp (quality schema).
4. Incident Impact — open incidents, severity, affected assets and resolution state.

## Trust data
Quality tables live in the quality schema: evaluation_runs and check_results. Incident lifecycle data lives in incidents.incident_records. Relate evaluations and incidents to the selected batch_id. A trust state of Untrusted should be visible and should not be hidden by KPI visuals.

## Refresh
Refresh after dbt build and quality evaluation. The Dagster job currently orchestrates generation, ingestion, dbt build and evaluation. Configure Power BI gateway/refresh separately for a hosted environment; this repository does not publish a PBIX or configure a cloud gateway.
