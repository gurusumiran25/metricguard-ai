"""Evidence-backed quality checks, explainable trust scoring and incident lifecycle."""
from __future__ import annotations
from typing import Any
import psycopg
from psycopg.types.json import Jsonb
from metricguard.database import database_url

WEIGHTS={"warning":8,"critical":25}
ASSETS={"missing_payments":["mart_daily_kpis","Payment Health"],"negative_payment":["fct_payments","Payment Health"],
"refund_exceeds_order":["fct_refunds","Net Revenue"],"unknown_product":["mart_sales_by_category","Category Sales"],
"unknown_customer":["mart_sales_by_city","City Sales"],"invalid_order_timestamp":["fct_orders","Order Trends"],
"schema_drift":["stg_orders","Transformation Pipeline"],"unexpected_category":["stg_products","Category Sales"],"row_count_drop":["mart_daily_kpis","Executive Dashboard"],
"revenue_reconciliation":["mart_daily_kpis","Net Revenue"],"payment_order_reconciliation":["fct_payments","fct_orders","Payment Reconciliation"]}

def _result(key,passed,severity,message,observed=None):
 return {"check_key":key,"passed":passed,"severity":severity,"message":message,"observed_value":observed or {}}

def calculate_trust(checks:list[dict[str,Any]])->tuple[float,str,list[dict[str,Any]]]:
 failed=[c for c in checks if not c["passed"]]
 score=max(0.0,round(100-sum(WEIGHTS[c["severity"]] for c in failed),2))
 state="Untrusted" if any(c["severity"]=="critical" for c in failed) else ("At Risk" if failed else "Healthy")
 return score,state,failed

def evaluate_batch(batch_id:int,conninfo:str|None=None)->dict[str,Any]:
 checks=[]
 with psycopg.connect(conninfo or database_url()) as conn:
  batch=conn.execute("select business_date,scenario,metadata from ops.ingestion_batches where batch_id=%s",(batch_id,)).fetchone()
  if not batch: raise ValueError(f"Unknown batch_id: {batch_id}")
  counts=dict(conn.execute("select domain,count(*) from raw.source_records where batch_id=%s group by domain",(batch_id,)).fetchall())
  n_orders,n_payments=counts.get("orders",0),counts.get("payments",0)
  checks.append(_result("missing_payments",n_payments>0 or n_orders==0,"critical","Payment records missing for a batch with orders." if n_orders and not n_payments else "Payment file presence check passed.",{"orders":n_orders,"payments":n_payments}))
  sql_checks=[
   ("negative_payment","select count(*) from analytics_gold.fct_payments where batch_id=%s and amount<0","critical","Negative payment amounts detected."),
   ("invalid_order_amount","select count(*) from analytics_gold.fct_orders where batch_id=%s and (order_amount is null or order_amount<=0)","critical","Order amount is null, zero or negative."),
   ("invalid_payment_amount","select count(*) from analytics_gold.fct_payments where batch_id=%s and amount is null","critical","Payment amount is missing or invalid."),
   ("payment_order_reconciliation","select count(*) from (select o.order_id,o.order_amount,coalesce(sum(p.amount) filter(where p.status='success'),0) paid from analytics_gold.fct_orders o left join analytics_gold.fct_payments p on p.batch_id=o.batch_id and p.order_id=o.order_id where o.batch_id=%s and o.status='completed' group by o.order_id,o.order_amount having abs(o.order_amount-coalesce(sum(p.amount) filter(where p.status='success'),0))>0.01) q","critical","Successful payments do not reconcile to completed order amounts."),
   ("refund_exceeds_order","select count(*) from analytics_gold.fct_refunds r join analytics_gold.fct_orders o on o.batch_id=r.batch_id and o.order_id=r.order_id where r.batch_id=%s and r.status='success' and r.amount>o.order_amount","critical","Successful refund exceeds order amount."),
   ("unknown_product","select count(*) from analytics_gold.fct_orders o left join analytics_staging.stg_products p on p.batch_id=o.batch_id and p.product_id=o.product_id where o.batch_id=%s and p.product_id is null","warning","Orders reference unknown products."),
   ("unknown_customer","select count(*) from analytics_gold.fct_orders o left join analytics_staging.stg_customers c on c.batch_id=o.batch_id and c.customer_id=o.customer_id where o.batch_id=%s and c.customer_id is null","warning","Orders reference unknown customers."),
   ("invalid_order_timestamp","select count(*) from analytics_staging.stg_orders where batch_id=%s and order_ts is null","warning","Order timestamps are missing or invalid."),
   ("schema_drift","select count(*) from analytics_staging.stg_orders where batch_id=%s and has_unexpected_order_amount_usd","critical","Unexpected order schema field detected."),
   ("unexpected_category","select count(*) from analytics_staging.stg_products where batch_id=%s and category not in ('Electronics','Home','Fashion','Beauty')","warning","Unapproved product category detected."),
  ]
  for key,sql,severity,msg in sql_checks:
   count=conn.execute(sql,(batch_id,)).fetchone()[0]
   checks.append(_result(key,count==0,severity,msg if count else msg.replace("detected","not detected").replace("are missing or invalid","are valid"),{"affected_rows":count}))
  scenario=batch[1]
  metadata=batch[2] or {}
  fault=scenario in ("row_count_drop","revenue_drop")
  checks.append(_result("row_count_drop",not fault,"warning","Reduced order population fault scenario." if fault else "No explicit row-count-drop scenario.",{"scenario":scenario,"orders":n_orders}))
  late_hours=int(metadata.get("late_by_hours",0))
  checks.append(_result("late_batch",late_hours<=8,"warning","Batch exceeded the 8-hour freshness threshold." if late_hours>8 else "Batch freshness threshold passed.",{"late_by_hours":late_hours,"threshold_hours":8}))
  kpi_version=metadata.get("kpi_definition_version","v1")
  checks.append(_result("changed_kpi_definition",kpi_version=="v1","critical","Unapproved KPI definition version detected." if kpi_version!="v1" else "KPI definition version is approved.",{"version":kpi_version}))
  join_fault=bool(metadata.get("join_cardinality_fault",False))
  checks.append(_result("inflated_join",not join_fault,"critical","Synthetic join-cardinality fault marker detected." if join_fault else "No synthetic join-cardinality fault marker.",{"fault_marker":join_fault}))
  mismatch=conn.execute("select count(*) from analytics_gold.mart_daily_kpis where batch_id=%s and abs(net_revenue-(successful_payment_amount-successful_refund_amount))>0.01",(batch_id,)).fetchone()[0]
  checks.append(_result("revenue_reconciliation",mismatch==0,"critical","Net revenue reconciliation mismatch." if mismatch else "Net revenue reconciliation passed.",{"mismatched_rows":mismatch}))
  score,state,failed=calculate_trust(checks)
  with conn.transaction():
   eid=conn.execute("""insert into quality.evaluation_runs(batch_id,trust_score,trust_state,check_count,failed_count)
    values(%s,%s,%s,%s,%s) on conflict(batch_id) do update set trust_score=excluded.trust_score,
    trust_state=excluded.trust_state,check_count=excluded.check_count,failed_count=excluded.failed_count,
    evaluated_at=now() returning evaluation_id""",(batch_id,score,state,len(checks),len(failed))).fetchone()[0]
   for c in checks:
    conn.execute("""insert into quality.check_results(evaluation_id,check_key,severity,passed,observed_value,message)
     values(%s,%s,%s,%s,%s,%s) on conflict(evaluation_id,check_key) do update set severity=excluded.severity,
     passed=excluded.passed,observed_value=excluded.observed_value,message=excluded.message,created_at=now()""",
     (eid,c["check_key"],c["severity"],c["passed"],Jsonb(c["observed_value"]),c["message"]))
    if not c["passed"]:
     conn.execute("""insert into incidents.incident_records(batch_id,check_key,title,severity,affected_assets,evidence)
      values(%s,%s,%s,%s,%s,%s) on conflict(batch_id,check_key) do update set title=excluded.title,
      severity=excluded.severity,affected_assets=excluded.affected_assets,evidence=excluded.evidence,last_seen_at=now()
      where incidents.incident_records.status<>'resolved'""",
      (batch_id,c["check_key"],c["message"],"critical" if c["severity"]=="critical" else "medium",
       Jsonb(ASSETS.get(c["check_key"],["Data Platform"])),Jsonb(c["observed_value"])))
  return {"batch_id":batch_id,"evaluation_id":eid,"trust_score":score,"trust_state":state,
   "check_count":len(checks),"failed_count":len(failed),"checks":checks}
