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
    if len(expected) < 43:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured safely; use a token generated from at least 32 random bytes.",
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
    read_token = os.getenv("METRICGUARD_API_TOKEN", "").strip()
    if len(expected) < 43 or len(read_token) < 43 or secrets.compare_digest(expected, read_token):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin authorization is not configured safely; use distinct tokens generated from at least 32 random bytes.",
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
@app.get("/health/live")
def liveness():
    """Report process liveness without depending on downstream services."""
    return {"status": "alive", "service": "metricguard-api"}


@app.get("/health")
def health():
    """Report readiness by checking the database dependency."""
    try:
        query("select 1")
        return {"status": "healthy", "service": "metricguard-api"}
    except Exception as exc:
        raise HTTPException(503, "Database unavailable") from exc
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
@app.get("/pipeline/runs", dependencies=[Depends(require_api_token)])
def pipeline_runs(limit: int = 30):
    """Return recent Dagster run outcomes, including failed step and error context."""
    return query("""select run_id,job_name,status,started_at,finished_at,failed_step,error,updated_at
                   from ops.pipeline_runs order by started_at desc nulls last limit %s""",
                 (max(1, min(limit, 100)),))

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
def _display_number(value: Any, style: str = "number") -> str:
    """Format database values for people, not as Python/JSON representations."""
    if value is None:
        return "Not available"
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if style == "money":
        # Indian digit grouping: 549676.75 -> 5,49,676.75
        whole, fraction = f"{abs(number):.2f}".split(".")
        if len(whole) > 3:
            last_three = whole[-3:]
            leading = whole[:-3]
            groups = []
            while leading:
                groups.insert(0, leading[-2:])
                leading = leading[:-2]
            whole = ",".join(groups + [last_three])
        sign = "-" if number < 0 else ""
        return f"₹{sign}{whole}.{fraction}"
    if style == "percent":
        return f"{number:.1%}"
    if style == "score":
        return f"{number:.0f}/100"
    return f"{number:,.2f}".rstrip("0").rstrip(".") if number % 1 else f"{number:,.0f}"


def _plain_language_fallback(batch: dict[str, Any], kpis: dict[str, Any] | None,
                             checks: list[dict[str, Any]], question: str) -> str:
    """Create a readable, evidence-backed answer even when no AI key is configured."""
    trust = batch.get("trust_state") or "Not evaluated"
    score = _display_number(batch.get("trust_score"), "score")
    failed = [item for item in checks if not item.get("passed")]
    passed = len(checks) - len(failed)
    lines = [
        "### 1. Overall status",
        f"- **Batch:** #{batch['batch_id']} | **Business date:** {batch.get('business_date')}",
        f"- **Scenario:** {batch.get('scenario')}",
        f"- **Data trust:** **{trust}** (score: {score}).",
        f"- **Quality checks:** {passed} passed and {len(failed)} failed.",
    ]
    if kpis is not None:
        metric_specs = [
            ("Net revenue", "net_revenue", "money"),
            ("Orders placed", "orders_placed", "number"),
            ("Completed orders", "completed_orders", "number"),
            ("Payment failure rate", "payment_failure_rate", "percent"),
            ("Session conversion rate", "session_conversion_rate", "percent"),
            ("Average order value", "average_order_value", "money"),
            ("Successful refunds", "successful_refund_amount", "money"),
        ]
        lines += ["", "### 2. Business performance"]
        for label, key, style in metric_specs:
            value = kpis.get(key) if hasattr(kpis, "get") else None
            if value is not None:
                lines.append(f"- **{label}:** {_display_number(value, style)}.")
        orders = kpis.get("orders_placed") if hasattr(kpis, "get") else None
        completed = kpis.get("completed_orders") if hasattr(kpis, "get") else None
        if orders is not None and completed is not None:
            lines.append(f"- **Order completion:** {completed} of {orders} orders were completed.")
        failure_rate = kpis.get("payment_failure_rate") if hasattr(kpis, "get") else None
        if failure_rate is not None:
            try:
                if float(failure_rate) == 0:
                    lines.append("- **Payment interpretation:** No payment failures were recorded in this batch.")
                elif float(failure_rate) > 0:
                    lines.append("- **Payment interpretation:** Some payment attempts failed; review the payment flow before assuming all demand converted.")
            except (TypeError, ValueError):
                pass
    else:
        lines += ["", "### 2. Business performance",
                  "- KPI mart is not available for this batch, so revenue and conversion cannot be assessed yet."]

    lines += ["", "### 3. Data-quality risks"]
    if failed:
        for item in failed:
            key = str(item.get("check_key") or "Quality check").replace("_", " ").capitalize()
            message = item.get("message") or "The check did not pass."
            observed = item.get("observed_value")
            if isinstance(observed, dict):
                readable = ", ".join(
                    f"{str(k).replace('_', ' ')}: {v}" for k, v in observed.items()
                )
                detail = f" Affected details: {readable}." if readable else ""
            elif observed is not None:
                detail = f" Observed value: {observed}."
            else:
                detail = ""
            lines.append(f"- **{key}:** {message}{detail}")
        lines.append("- **Why this matters:** affected records or joins may make otherwise plausible KPIs incomplete or misleading.")
    else:
        lines.append("- No failed quality checks were returned for this batch.")
        if trust != "Healthy":
            lines.append("- The batch is not marked Healthy. Review the latest trust evaluation before using the KPIs.")
    lines += ["", "### 4. Recommended actions"]
    if failed:
        lines.append("- Investigate each failed check above and correct the source data or transformation that caused it.")
        lines.append("- Re-run the quality evaluation and dbt pipeline after the correction; compare the new trust score before using the KPIs.")
        lines.append("- Keep this batch flagged for review until the failed checks are resolved.")
    elif trust == "Healthy":
        lines.append("- The recorded checks show no failures. Continue monitoring the next batch and compare its KPIs with this baseline.")
    else:
        lines.append("- Ask the data owner to review the trust evaluation and resolve the reason the batch is not Healthy before publishing its KPIs.")
    lines += ["", "### 5. Evidence and scope",
              f"- This explanation uses batch #{batch['batch_id']} only; it does not combine other batches.",
              "- Values above come from the selected batch's KPI mart and recorded quality checks.",
              f"- Your question: {question}"]
    if batch.get("loaded_at"):
        lines.insert(3, f"- **Last loaded:** {batch['loaded_at']}.")
    return "\n".join(lines)


@app.post("/copilot/ask", dependencies=[Depends(require_api_token)])
def copilot_ask(req: AskRequest):
    batches = query("""select b.batch_id,b.business_date,b.scenario,b.loaded_at,q.trust_score,q.trust_state,q.failed_count
    from ops.ingestion_batches b left join quality.evaluation_runs q using(batch_id)
    where (%s is null or b.batch_id=%s) order by b.loaded_at desc limit 1""",
                    (req.batch_id, req.batch_id))
    if not batches:
        raise HTTPException(404, "No ingested batch available.")
    batch = batches[0]
    kpi_rows = query("select * from analytics_gold.mart_daily_kpis where batch_id=%s",
                     (batch["batch_id"],))
    kpis = kpi_rows[0] if kpi_rows else None
    checks = query("""select c.check_key,c.severity,c.passed,c.message,c.observed_value
    from quality.check_results c join quality.evaluation_runs e using(evaluation_id)
    where e.batch_id=%s""", (batch["batch_id"],))
    evidence = {"batch": batch, "kpis": kpis, "checks": checks}
    fallback = _plain_language_fallback(batch, kpis, checks, req.question)

    if os.getenv("OPENAI_API_KEY", "").strip():
        try:
            from openai import OpenAI
            response = OpenAI().responses.create(
                model=os.getenv("METRICGUARD_AI_MODEL", "gpt-4.1-mini"),
                instructions=(
                    "You are MetricGuard AI, a business analytics and data-trust copilot. "
                    "Answer in simple, professional language using short bullet points and clear headings. "
                    "Always structure answers as: overall status; business performance; data-quality risks; "
                    "recommended actions; evidence. Explain what each metric means and why each failed check "
                    "matters to a business user. Use only supplied evidence; never invent values, causes, "
                    "comparisons or actions that require unavailable data. If a value is absent, say so. "
                    "Keep the answer concise and understandable. Never expose raw JSON/Python dictionaries. "
                    "Never generate or execute SQL."
                ),
                input=f"User question: {req.question}\nSelected batch evidence: {evidence}",
            )
            answer = response.output_text.strip() or fallback
            provider = "openai" if response.output_text.strip() else "evidence-fallback"
        except Exception:
            answer = fallback
            provider = "evidence-fallback"
    else:
        answer = fallback
        provider = "evidence-fallback"
    return {"answer": answer, "provider": provider, "evidence": evidence}
