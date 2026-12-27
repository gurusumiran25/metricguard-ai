"""Dagster daily generate → ingest → dbt → trust → notification pipeline."""
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import os
import re
import subprocess
import requests
import psycopg
from dagster import DefaultScheduleStatus, Definitions, RetryPolicy, ScheduleDefinition, failure_hook, job, op
from metricguard.generator import generate_batch
from metricguard.database import database_url, ingest_batch
from metricguard.trust import evaluate_batch

RETRY = RetryPolicy(max_retries=2, delay=15)


def build_notification_text(result: dict) -> str:
    """Build a concise daily alert with actionable failed-check evidence."""
    state = result.get("trust_state", "Unknown")
    lines = [
        f"MetricGuard {state} · score {result.get('trust_score', 'n/a')} · batch {result.get('batch_id', 'unknown')}",
        f"Failed checks: {result.get('failed_count', 0)}",
    ]
    failed_checks = [check for check in result.get("checks", []) if not check.get("passed", True)]
    if not failed_checks:
        if result.get("failed_count", 0):
            lines.append("Failed-check detail was not included in the evaluation payload.")
        else:
            lines.append("All evaluated quality checks passed.")
    else:
        lines.append("Actionable quality evidence:")
        for check in failed_checks[:5]:
            severity = str(check.get("severity", "unknown")).upper()[:30]
            key = safe_failure_error(str(check.get("check_key", "unknown_check"))) or "unknown_check"
            message = safe_failure_error(str(check.get("message", "No check message supplied.")))
            safe_key = " ".join(key.split())[:100]
            safe_message = " ".join((message or "No check message supplied.").split())[:300]
            lines.append(f"- [{severity}] {safe_key}: {safe_message}")
        remaining = len(failed_checks) - 5
        if remaining > 0:
            lines.append(f"- …and {remaining} additional failed checks.")
    return "\n".join(lines)


def build_failure_notification_text(op_name: str, run_id: str, error: str) -> str:
    """Format a concise, safe-to-share Dagster step failure alert."""
    sanitized_error = safe_failure_error(error) or "No error detail was supplied."
    safe_error = " ".join(sanitized_error.split())[:500]
    return "\n".join([
        "MetricGuard daily pipeline FAILED",
        f"Failed step: {op_name or 'unknown'}",
        f"Dagster run: {run_id or 'unknown'}",
        f"Error: {safe_error}",
        "Action: inspect this Dagster run's step logs, correct the cause, then retry or backfill.",
    ])


def send_webhook_notification(webhook: str, message: str, timeout: int = 15) -> int:
    """Post a notification and raise on transport or non-success HTTP responses."""
    response = requests.post(webhook, json={"text": message}, timeout=timeout)
    response.raise_for_status()
    return response.status_code


def deliver_failure_notification(context, webhook: str | None) -> bool:
    """Deliver a failure alert without allowing alert errors to mask the run failure."""
    if not webhook:
        context.log.warning("Pipeline failed; no alert webhook is configured.")
        return False
    error = context.op_exception
    message = build_failure_notification_text(
        context.op.name,
        context.run_id,
        str(error) if error is not None else "Dagster reported an operation failure without exception detail.",
    )
    try:
        send_webhook_notification(webhook, message, timeout=10)
        return True
    except Exception as exc:  # alerting is best-effort; preserve the original pipeline failure
        # HTTP client exceptions may include the full webhook URL, which can contain a secret.
        context.log.error(
            f"Failure alert delivery also failed ({type(exc).__name__}); "
            "webhook details were omitted."
        )
        return False


def safe_failure_error(error: Exception | str | None) -> str | None:
    """Return useful run-history context without persisting credential-bearing values."""
    if error is None:
        return None
    message = " ".join(str(error).split())
    message = re.sub(
        r"(?i)([A-Za-z0-9_-]*(?:password|passwd|pwd|access[_-]?token|refresh[_-]?token|api[_-]?token|token|api[_-]?key|client[_-]?secret|secret)[A-Za-z0-9_-]*)(\s*[:=]\s*)[^\s,;]+",
        r"\1\2[REDACTED]",
        message,
    )
    message = re.sub(
        r"(?i)(postgres(?:ql)?://)[^\s/@]+:[^\s/@]+@",
        r"\1[REDACTED]@",
        message,
    )
    message = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [REDACTED]", message)
    message = re.sub(r"(?i)\b(authorization)(\s*[:=]\s*)(?:Bearer\s+)?[^\s,;]+", r"\1\2[REDACTED]", message)
    # URLs may embed webhook tokens or signed query parameters; omit them entirely.
    message = re.sub(r"(?i)\b[A-Za-z][A-Za-z0-9+.-]*://[^\s]+", "[REDACTED_URL]", message)
    return message[:1000] or type(error).__name__

@failure_hook
def notify_pipeline_failure(context):
    """Send a best-effort webhook alert when any pipeline op fails."""
    _record_run_event(context.run_id, "metricguard_daily_pipeline", "failed", context.op.name,
                      safe_failure_error(context.op_exception))
    deliver_failure_notification(context, os.getenv("METRICGUARD_ALERT_WEBHOOK_URL"))


def _record_run_event(run_id: str, job_name: str, status: str, failed_step: str | None = None, error: str | None = None) -> bool:
    """Persist a Dagster run lifecycle state; never mask the pipeline outcome."""
    try:
        with psycopg.connect(database_url()) as conn:
            conn.execute(
                """INSERT INTO ops.pipeline_runs (run_id, job_name, status, started_at, finished_at, failed_step, error, updated_at)
                   VALUES (%s, %s, %s, CASE WHEN %s='running' THEN NOW() ELSE NULL END,
                           CASE WHEN %s IN ('succeeded','failed') THEN NOW() ELSE NULL END, %s, %s, NOW())
                   ON CONFLICT (run_id) DO UPDATE SET status=EXCLUDED.status,
                     finished_at=CASE WHEN EXCLUDED.status IN ('succeeded','failed') THEN NOW() ELSE ops.pipeline_runs.finished_at END,
                     failed_step=COALESCE(EXCLUDED.failed_step, ops.pipeline_runs.failed_step),
                     error=COALESCE(EXCLUDED.error, ops.pipeline_runs.error), updated_at=NOW()""",
                (run_id, job_name, status, status, status, failed_step, error),
            )
        return True
    except Exception:
        return False


@op
def start_pipeline_run(context):
    """Create run history without making observability a hard dependency."""
    if not _record_run_event(context.run_id, "metricguard_daily_pipeline", "running"):
        context.log.warning("Pipeline run history could not be written; continuing without it.")
    return context.run_id


@op
def complete_pipeline_run(context, notification_result, run_id: str):
    """Mark a fully completed pipeline run as successful."""
    if not _record_run_event(run_id, "metricguard_daily_pipeline", "succeeded"):
        context.log.warning("Pipeline succeeded, but its run-history status could not be updated.")
    return {"run_id": run_id, "status": "succeeded"}


@op(retry_policy=RETRY)
def generate_daily_batch(context, run_id: str):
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
    status_code = send_webhook_notification(webhook, build_notification_text(result))
    return {"sent": True, "status_code": status_code}


@job(hooks={notify_pipeline_failure})
def metricguard_daily_pipeline():
    run_id = start_pipeline_run()
    result = evaluate_daily_batch(transform_daily_batch(ingest_daily_batch(generate_daily_batch(run_id))))
    notification = notify_daily_result(result)
    complete_pipeline_run(notification, run_id)


daily_schedule = ScheduleDefinition(
    job=metricguard_daily_pipeline,
    cron_schedule=os.getenv("METRICGUARD_DAILY_CRON", "7 8 * * *"),
    execution_timezone="Asia/Kolkata",
    name="metricguard_daily_0807",
    default_status=DefaultScheduleStatus.RUNNING,
)
defs = Definitions(jobs=[metricguard_daily_pipeline], schedules=[daily_schedule])
