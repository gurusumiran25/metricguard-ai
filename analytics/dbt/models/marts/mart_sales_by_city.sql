select
    o.batch_id, o.business_date, o.scenario,
    coalesce(c.city, 'UNKNOWN') as city,
    count(*) as completed_orders,
    sum(o.order_amount)::numeric(18,2) as gross_order_value
from {{ ref('fct_orders') }} o
left join {{ ref('stg_customers') }} c
    on c.batch_id = o.batch_id and c.customer_id = o.customer_id
where o.status = 'completed'
group by o.batch_id, o.business_date, o.scenario, coalesce(c.city, 'UNKNOWN')
