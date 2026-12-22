select
    r.batch_id,
    b.business_date,
    b.scenario,
    r.record_id as source_record_id,
    r.payload ->> 'event_id' as event_id,
    r.payload ->> 'session_id' as session_id,
    r.payload ->> 'customer_id' as customer_id,
    r.payload ->> 'event_type' as event_type,
    case when pg_input_is_valid(r.payload ->> 'event_ts', 'timestamp with time zone')
         then (r.payload ->> 'event_ts')::timestamptz end as event_ts,
    r.payload ->> 'order_id' as order_id
from {{ source('raw', 'source_records') }} r
join {{ source('ops', 'ingestion_batches') }} b using (batch_id)
where r.domain = 'web_events'
