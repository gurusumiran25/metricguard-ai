select
    r.batch_id,
    b.business_date,
    b.scenario,
    r.record_id as source_record_id,
    r.payload ->> 'order_id' as order_id,
    r.payload ->> 'customer_id' as customer_id,
    r.payload ->> 'product_id' as product_id,
    case when pg_input_is_valid(r.payload ->> 'order_ts', 'timestamp with time zone')
         then (r.payload ->> 'order_ts')::timestamptz end as order_ts,
    case when pg_input_is_valid(r.payload ->> 'quantity', 'integer')
         then (r.payload ->> 'quantity')::integer end as quantity,
    case when pg_input_is_valid(r.payload ->> 'order_amount', 'numeric')
         then (r.payload ->> 'order_amount')::numeric end as order_amount,
    r.payload ->> 'status' as status,
    (r.payload ? 'order_amount_usd') as has_unexpected_order_amount_usd
from {{ source('raw', 'source_records') }} r
join {{ source('ops', 'ingestion_batches') }} b using (batch_id)
where r.domain = 'orders'
