"""Dagster daily generate → ingest → dbt → trust → notification pipeline."""
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import os
import subprocess
import requests
from dagster import DefaultScheduleStatus, Definitions, RetryPolicy, ScheduleDefinition, job, op
from metricguard.generator import generate_batch
from metricguard.database import ingest_batch
from metricguard.trust import evaluate_batch

RETRY = RetryPolicy(max_retries=2, delay=15)

@op(retry_policy=RETRY)
def generate_daily_batch(context):
    configured_date = os.getenv("METRICGUARD_BUSINESS_DATE")
    business_date = date.fromisoformat(configured_date) if configured_date else datetime.now(ZoneInfo("Asia/Kolkata")).date()
    batch = generate_batch(business_date, os.getenv("METRICGUARD_SCENARIO", "clean"),
                           seed=int(os.getenv("METRICGUARD_SEED", "42")),
                           sessions=int(os.getenv("METRICGUARD_SESSIONS", "120")))
    context.log.info(f"Generated batch for {business_date}: {len(batch['orders'])} orders")
    return batch

@op(retry_policy=RETRY)
def ingest_daily_batch(batch):
    result = ingest_batch(batch)
    return result["batch_id"]

@op(retry_policy=RETRY)
def transform_daily_batch(batch_id):
    project = str(Path(__file__).resolve().parents[1] / "analytics" / "dbt")
    subprocess.run(["dbt", "build", "--project-dir", project, "--profiles-dir", project], check=True)
    return batch_id

@op(retry_policy=RETRY)
def evaluate_daily_batch(context, batch_id):
    result = evaluate_batch(batch_id)
    context.log.info(f"Trust {result['trust_state']} ({result['trust_score']}); failed checks={result['failed_count']}")
    return result

@op(retry_policy=RETRY)
def notify_daily_result(context, result):
    webhook = os.getenv("METRICGUARD_ALERT_WEBHOOK_URL")
    if not webhook:
        context.log.info("No alert webhook configured; notification skipped.")
        return {"sent": False, "reason": "webhook_not_configured"}
    response = requests.post(webhook, json={
        "text": f"MetricGuard {result['trust_state']} · score {result['trust_score']} · batch {result['batch_id']} · failed checks {result['failed_count']}"
    }, timeout=15)
    response.raise_for_status()
    return {"sent": True, "status_code": response.status_code}

@job
def metricguard_daily_pipeline():
    result = evaluate_daily_batch(transform_daily_batch(ingest_daily_batch(generate_daily_batch())))
    notify_daily_result(result)

daily_schedule = ScheduleDefinition(
    job=metricguard_daily_pipeline,
    cron_schedule="7 8 * * *",
    execution_timezone="Asia/Kolkata",
    name="metricguard_daily_0807",
    default_status=DefaultScheduleStatus.RUNNING,
)
defs = Definitions(jobs=[metricguard_daily_pipeline], schedules=[daily_schedule])
