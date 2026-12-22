# MetricGuard AI — KPI dictionary (Phase 3 baseline)

All marts are scoped by `batch_id`, business date and scenario. A batch is the reproducible unit of analysis; do not combine clean and fault-injection scenarios without explicitly filtering them.

| KPI | Definition | Phase 3 rule |
|---|---|---|
| Orders placed | Count of order records | All order statuses |
| Completed orders | Count of orders with status `completed` | Completed only |
| Cancelled orders | Count of orders with status `cancelled` | Cancelled only |
| Gross order value | Sum of order amount for completed orders | Before refunds |
| Successful payments | Count of payments with status `success` | Payment records |
| Successful payment amount | Sum of successful payment amounts | Successful only |
| Successful refunds | Count of refunds with status `success` | Successful only |
| Successful refund amount | Sum of successful refund amounts | Successful only |
| Net revenue | Successful payment amount minus successful refund amount | May be negative in intentionally faulted data; quality engine evaluates validity |
| Payment failure rate | Non-success payment attempts divided by all payment attempts | Null when no attempts |
| Average order value | Gross order value divided by completed orders | Null when no completed orders |
| Funnel sessions | Distinct sessions with each event type | Session-level counts |
| Session conversion rate | Sessions with `purchase_completed` divided by all observed sessions | Null when no sessions |
| Sales by category/city | Completed order count and gross order value grouped by dimension | Left joins retain unknown references as `UNKNOWN` |

## Time and refund boundaries
- Business date comes from the ingestion batch manifest, not from a derived local-time conversion.
- Event and order timestamps are parsed as timezone-aware timestamps in staging. Invalid values become null so Phase 4 can report evidence instead of aborting the entire transformation.
- Partial refunds are subtracted at their recorded successful refund amount.
- Cancelled orders are excluded from gross order value and average order value.
- Payment and refund amounts are aggregated independently before joining to daily KPIs. This avoids multiplying amounts when an order has multiple payment/refund rows.
- KPI outputs remain batch-specific so faulted scenarios can be compared with the clean baseline without silently blending them.

This is the initial governed KPI contract. Changes must be versioned and surfaced as definition-change incidents in Phase 4.
