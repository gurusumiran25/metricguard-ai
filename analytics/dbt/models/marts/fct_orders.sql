select
    batch_id, business_date, scenario, order_id, customer_id, product_id,
    order_ts, quantity, order_amount, status
from {{ ref('stg_orders') }}
