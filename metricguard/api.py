"""Read-only analytics API and evidence-grounded copilot."""
from __future__ import annotations
import os
from typing import Any
import psycopg
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import secrets
from pydantic import BaseModel,Field
from metricguard.database import database_url
from metricguard.trust import evaluate_batch
app=FastAPI(title="MetricGuard AI API",version="0.3.0",description="Governed KPI, quality, incident and copilot API.")
bearer_scheme = HTTPBearer(auto_error=False)

def require_api_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> None:
    """Require a configured bearer token for every non-health API route."""
    expected = os.getenv("METRICGUARD_API_TOKEN", "").strip()
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured.",
        )
    supplied = credentials.credentials if credentials and credentials.scheme.lower() == "bearer" else ""
    if not supplied or not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid bearer token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
def require_admin_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> None:
    """Require a separate admin credential for state-changing operations."""
    expected = os.getenv("METRICGUARD_ADMIN_TOKEN", "").strip()
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin authorization is not configured.",
        )
    supplied = credentials.credentials if credentials and credentials.scheme.lower() == "bearer" else ""
    if not supplied or not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN if supplied else status.HTTP_401_UNAUTHORIZED,
            detail="An admin bearer token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

def query(sql:str,params:tuple=())->list[dict[str,Any]]:
 with psycopg.connect(database_url(),row_factory=psycopg.rows.dict_row) as conn:
  return [dict(r) for r in conn.execute(sql,params).fetchall()]
class AskRequest(BaseModel):
 question:str=Field(min_length=3,max_length=1200)
 batch_id:int|None=None
@app.get("/health")
def health():
 try: query("select 1"); return {"status":"healthy","service":"metricguard-api"}
 except Exception as exc: raise HTTPException(503,"Database unavailable") from exc
@app.get("/batches", dependencies=[Depends(require_api_token)])
def batches(limit:int=30):
 return query("""select b.batch_id,b.business_date,b.scenario,b.status,b.loaded_at,q.trust_score,q.trust_state,q.failed_count
 from ops.ingestion_batches b left join quality.evaluation_runs q using(batch_id) order by b.loaded_at desc limit %s""",(max(1,min(limit,200)),))
@app.get("/kpis/{batch_id}", dependencies=[Depends(require_api_token)])
def kpis(batch_id:int):
 rows=query("select * from analytics_gold.mart_daily_kpis where batch_id=%s",(batch_id,))
 if not rows: raise HTTPException(404,"KPI mart missing; run dbt build.")
 return rows[0]
@app.get("/sales/category/{batch_id}", dependencies=[Depends(require_api_token)])
def sales_by_category(batch_id:int):
 return query("select * from analytics_gold.mart_sales_by_category where batch_id=%s order by gross_order_value desc",(batch_id,))
@app.get("/sales/city/{batch_id}", dependencies=[Depends(require_api_token)])
def sales_by_city(batch_id:int):
 return query("select * from analytics_gold.mart_sales_by_city where batch_id=%s order by gross_order_value desc",(batch_id,))
@app.get("/quality/{batch_id}", dependencies=[Depends(require_api_token)])
def quality(batch_id:int):
 rows=query("""select e.evaluation_id,e.trust_score,e.trust_state,e.check_count,e.failed_count,e.evaluated_at,
 c.check_key,c.severity,c.passed,c.observed_value,c.message from quality.evaluation_runs e
 left join quality.check_results c using(evaluation_id) where e.batch_id=%s order by c.check_id""",(batch_id,))
 if not rows: raise HTTPException(404,"Quality evaluation not found.")
 return rows
@app.post("/quality/{batch_id}/evaluate", dependencies=[Depends(require_admin_token)])
def run_quality(batch_id:int):
 try: return evaluate_batch(batch_id)
 except ValueError as exc: raise HTTPException(404,str(exc)) from exc
@app.get("/incidents", dependencies=[Depends(require_api_token)])
def incidents(status:str|None=None,limit:int=100):
 if status and status not in {"open","acknowledged","resolved"}: raise HTTPException(400,"Invalid status.")
 sql="select * from incidents.incident_records"; params=()
 if status: sql+=" where status=%s"; params=(status,)
 return query(sql+" order by last_seen_at desc limit %s",params+(max(1,min(limit,300)),))
@app.post("/incidents/{incident_id}/acknowledge", dependencies=[Depends(require_admin_token)])
def acknowledge(incident_id:int):
 rows=query("update incidents.incident_records set status='acknowledged' where incident_id=%s and status='open' returning *",(incident_id,))
 if not rows: raise HTTPException(404,"Open incident not found.")
 return rows[0]
@app.post("/incidents/{incident_id}/resolve", dependencies=[Depends(require_admin_token)])
def resolve(incident_id:int):
 rows=query("update incidents.incident_records set status='resolved',resolved_at=now() where incident_id=%s and status<>'resolved' returning *",(incident_id,))
 if not rows: raise HTTPException(404,"Unresolved incident not found.")
 return rows[0]
@app.post("/copilot/ask", dependencies=[Depends(require_api_token)])
def copilot_ask(req:AskRequest):
 batches=query("""select b.batch_id,b.business_date,b.scenario,b.loaded_at,q.trust_score,q.trust_state,q.failed_count
 from ops.ingestion_batches b left join quality.evaluation_runs q using(batch_id)
 where (%s is null or b.batch_id=%s) order by b.loaded_at desc limit 1""",(req.batch_id,req.batch_id))
 if not batches: raise HTTPException(404,"No ingested batch available.")
 b=batches[0]; km=query("select * from analytics_gold.mart_daily_kpis where batch_id=%s",(b["batch_id"],))
 checks=query("""select c.check_key,c.severity,c.passed,c.message,c.observed_value from quality.check_results c
 join quality.evaluation_runs e using(evaluation_id) where e.batch_id=%s""",(b["batch_id"],))
 evidence={"batch":b,"kpis":km[0] if km else None,"checks":checks}
 failed=[x for x in checks if not x["passed"]]
 if os.getenv("OPENAI_API_KEY"):
  try:
   from openai import OpenAI
   response=OpenAI().responses.create(model=os.getenv("METRICGUARD_AI_MODEL","gpt-4.1-mini"),
    instructions="Answer only from supplied JSON evidence. Never invent metrics. State batch date, trust state and refresh timestamp. Flag missing or untrusted data. Never generate or execute SQL.",
    input=f"Question: {req.question}\nEvidence: {evidence}")
   answer=response.output_text; provider="openai"
  except Exception as exc: answer=f"AI provider unavailable ({type(exc).__name__}). Evidence: {evidence}"; provider="evidence-fallback"
 else:
  answer=(f"Batch {b['batch_id']} dated {b['business_date']} ({b['scenario']}). Trust: {b.get('trust_state') or 'not evaluated'} "
   f"(score {b.get('trust_score')}). Failed checks: {len(failed)}. KPI evidence: {km[0] if km else 'not built'}. "
   "Set OPENAI_API_KEY to enable natural-language model responses.")
  provider="evidence-fallback"
 return {"answer":answer,"provider":provider,"evidence":evidence}
