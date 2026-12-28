-- MetricGuard AI — Power BI source validation queries
-- Run against the same PostgreSQL database imported by Power BI.
-- Replace :batch_id with one concrete ops.ingestion_batches.batch_id.
-- These queries validate source grains and reconcile report totals; they do not
-- replace a refresh/reconciliation inside Power BI Desktop.

-- 1. Confirm KPI is exactly one row per batch.
SELECT batch_id, COUNT(*) AS row_count
FROM analytics_gold.mart_daily_kpis
GROUP BY batch_id
HAVING COUNT(*) <> 1;

-- 2. Executive KPI reconciliation. Net revenue is successful payments less
-- successful refunds, matching the canonical dbt mart definition.
SELECT
    k.batch_id,
    k.business_date,
    k.scenario,
    k.orders_placed,
    k.completed_orders,
    k.gross_order_value,
    k.payment_attempts,
    k.failed_payments,
    k.payment_failure_rate,
    k.sessions,
    k.purchase_sessions,
    k.session_conversion_rate,
    k.successful_payment_amount,
    k.successful_refund_amount,
    k.net_revenue,
    (k.successful_payment_amount - k.successful_refund_amount) AS recomputed_net_revenue,
    (k.net_revenue - (k.successful_payment_amount - k.successful_refund_amount)) AS net_revenue_delta
FROM analytics_gold.mart_daily_kpis AS k
WHERE k.batch_id = :batch_id;

-- 3. Category and city totals. Each result should reconcile to the matching
-- category/city visual and to completed-order gross value for this batch.
SELECT batch_id, SUM(completed_orders) AS completed_orders,
       SUM(gross_order_value) AS gross_order_value
FROM analytics_gold.mart_sales_by_category
WHERE batch_id = :batch_id
GROUP BY batch_id;

SELECT batch_id, SUM(completed_orders) AS completed_orders,
       SUM(gross_order_value) AS gross_order_value
FROM analytics_gold.mart_sales_by_city
WHERE batch_id = :batch_id
GROUP BY batch_id;

-- 4. Trust score/state and quality-check counts for the selected batch.
SELECT e.batch_id, e.evaluation_id, e.trust_score, e.trust_state,
       e.check_count, e.failed_count, e.evaluated_at,
       COUNT(c.check_id) AS imported_check_rows,
       COUNT(c.check_id) FILTER (WHERE NOT c.passed) AS imported_failed_rows
FROM quality.evaluation_runs AS e
LEFT JOIN quality.check_results AS c USING (evaluation_id)
WHERE e.batch_id = :batch_id
GROUP BY e.batch_id, e.evaluation_id, e.trust_score, e.trust_state,
         e.check_count, e.failed_count, e.evaluated_at;

-- 5. Incident lifecycle counts for the selected batch.
SELECT batch_id,
       COUNT(*) FILTER (WHERE status = 'open') AS open_incidents,
       COUNT(*) FILTER (WHERE status = 'acknowledged') AS acknowledged_incidents,
       COUNT(*) FILTER (WHERE status = 'resolved') AS resolved_incidents
FROM incidents.incident_records
WHERE batch_id = :batch_id
GROUP BY batch_id;

-- 6. Detect duplicate keys before configuring one-to-many relationships.
SELECT batch_id, COUNT(*) AS duplicate_rows
FROM analytics_gold.mart_sales_by_category
GROUP BY batch_id, category
HAVING COUNT(*) > 1;

SELECT batch_id, COUNT(*) AS duplicate_rows
FROM analytics_gold.mart_sales_by_city
GROUP BY batch_id, city
HAVING COUNT(*) > 1;
