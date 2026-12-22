select
    o.batch_id, o.business_date, o.scenario,
    coalesce(p.category, 'UNKNOWN') as category,
    count(*) as completed_orders,
    sum(o.order_amount)::numeric(18,2) as gross_order_value
from {{ ref('fct_orders') }} o
left join {{ ref('stg_products') }} p
    on p.batch_id = o.batch_id and p.product_id = o.product_id
where o.status = 'completed'
group by o.batch_id, o.business_date, o.scenario, coalesce(p.category, 'UNKNOWN')
