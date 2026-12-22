select
    r.batch_id,
    b.business_date,
    b.scenario,
    r.record_id as source_record_id,
    r.payload ->> 'customer_id' as customer_id,
    r.payload ->> 'city' as city
from {{ source('raw', 'source_records') }} r
join {{ source('ops', 'ingestion_batches') }} b using (batch_id)
where r.domain = 'customers'
