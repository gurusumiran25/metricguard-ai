select
    batch_id, business_date, scenario, payment_id, order_id, amount, status
from {{ ref('stg_payments') }}
