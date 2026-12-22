select
    batch_id, business_date, scenario, refund_id, order_id, amount, status
from {{ ref('stg_refunds') }}
