select batch_id
from {{ ref('mart_daily_kpis') }}
where net_revenue <> successful_payment_amount - successful_refund_amount
