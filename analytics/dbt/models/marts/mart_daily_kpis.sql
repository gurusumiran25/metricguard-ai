with orders as (
    select batch_id, business_date,
        count(*) as orders_placed,
        count(*) filter (where status = 'completed') as completed_orders,
        count(*) filter (where status = 'cancelled') as cancelled_orders,
        coalesce(sum(order_amount) filter (where status = 'completed'), 0) as gross_order_value
    from {{ ref('fct_orders') }}
    group by batch_id, business_date
),
payments as (
    select batch_id,
        count(*) as payment_attempts,
        count(*) filter (where status = 'success') as successful_payments,
        count(*) filter (where status <> 'success') as failed_payments,
        coalesce(sum(amount) filter (where status = 'success'), 0) as successful_payment_amount
    from {{ ref('fct_payments') }}
    group by batch_id
),
refunds as (
    select batch_id,
        count(*) filter (where status = 'success') as successful_refunds,
        coalesce(sum(amount) filter (where status = 'success'), 0) as successful_refund_amount
    from {{ ref('fct_refunds') }}
    group by batch_id
),
funnel as (
    select batch_id,
        count(distinct session_id) as sessions,
        count(distinct session_id) filter (where event_type = 'product_view') as product_view_sessions,
        count(distinct session_id) filter (where event_type = 'add_to_cart') as add_to_cart_sessions,
        count(distinct session_id) filter (where event_type = 'checkout_started') as checkout_sessions,
        count(distinct session_id) filter (where event_type = 'purchase_completed') as purchase_sessions
    from {{ ref('stg_web_events') }}
    group by batch_id
)
select
    b.batch_id,
    b.business_date,
    b.scenario,
    coalesce(o.orders_placed, 0) as orders_placed,
    coalesce(o.completed_orders, 0) as completed_orders,
    coalesce(o.cancelled_orders, 0) as cancelled_orders,
    coalesce(o.gross_order_value, 0)::numeric(18,2) as gross_order_value,
    coalesce(p.payment_attempts, 0) as payment_attempts,
    coalesce(p.successful_payments, 0) as successful_payments,
    coalesce(p.failed_payments, 0) as failed_payments,
    coalesce(p.successful_payment_amount, 0)::numeric(18,2) as successful_payment_amount,
    coalesce(r.successful_refunds, 0) as successful_refunds,
    coalesce(r.successful_refund_amount, 0)::numeric(18,2) as successful_refund_amount,
    (coalesce(p.successful_payment_amount, 0) - coalesce(r.successful_refund_amount, 0))::numeric(18,2) as net_revenue,
    case when coalesce(p.payment_attempts, 0) = 0 then null
         else p.failed_payments::numeric / p.payment_attempts end as payment_failure_rate,
    case when coalesce(o.completed_orders, 0) = 0 then null
         else o.gross_order_value / o.completed_orders end as average_order_value,
    coalesce(f.sessions, 0) as sessions,
    coalesce(f.product_view_sessions, 0) as product_view_sessions,
    coalesce(f.add_to_cart_sessions, 0) as add_to_cart_sessions,
    coalesce(f.checkout_sessions, 0) as checkout_sessions,
    coalesce(f.purchase_sessions, 0) as purchase_sessions,
    case when coalesce(f.sessions, 0) = 0 then null
         else f.purchase_sessions::numeric / f.sessions end as session_conversion_rate
from {{ source('ops', 'ingestion_batches') }} b
left join orders o using (batch_id, business_date)
left join payments p using (batch_id)
left join refunds r using (batch_id)
left join funnel f using (batch_id)
