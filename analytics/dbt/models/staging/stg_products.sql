select
    r.batch_id,
    b.business_date,
    b.scenario,
    r.record_id as source_record_id,
    r.payload ->> 'product_id' as product_id,
    r.payload ->> 'category' as category,
    case when pg_input_is_valid(r.payload ->> 'unit_price', 'numeric')
         then (r.payload ->> 'unit_price')::numeric end as unit_price
from {{ source('raw', 'source_records') }} r
join {{ source('ops', 'ingestion_batches') }} b using (batch_id)
where r.domain = 'products'
