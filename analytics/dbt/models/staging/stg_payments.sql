select
    r.batch_id,
    b.business_date,
    b.scenario,
    r.record_id as source_record_id,
    r.payload ->> 'payment_id' as payment_id,
    r.payload ->> 'order_id' as order_id,
    case when pg_input_is_valid(r.payload ->> 'amount', 'numeric')
         then (r.payload ->> 'amount')::numeric end as amount,
    r.payload ->> 'status' as status
from {{ source('raw', 'source_records') }} r
join {{ source('ops', 'ingestion_batches') }} b using (batch_id)
where r.domain = 'payments'
