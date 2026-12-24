"""Dagster schedule and alert contract tests."""
from types import SimpleNamespace

import pytest
import requests
from dagster import DefaultScheduleStatus
from metricguard.orchestration import (
    build_notification_text,
    daily_schedule,
    defs,
    metricguard_daily_pipeline,
    notify_pipeline_failure,
    send_webhook_notification,
)


def test_daily_schedule_is_0807_asia_kolkata():
    assert daily_schedule.cron_schedule == "7 8 * * *"
    assert daily_schedule.execution_timezone == "Asia/Kolkata"
    assert daily_schedule.name == "metricguard_daily_0807"


def test_daily_schedule_is_enabled_by_default():
    assert daily_schedule.default_status == DefaultScheduleStatus.RUNNING


def test_daily_pipeline_is_registered_with_failure_hook():
    assert metricguard_daily_pipeline.name == "metricguard_daily_pipeline"
    assert defs.get_job_def("metricguard_daily_pipeline") is metricguard_daily_pipeline
    assert defs.get_schedule_def("metricguard_daily_0807") is daily_schedule
    assert notify_pipeline_failure in metricguard_daily_pipeline.hook_defs


def test_notification_includes_failed_check_evidence():
    message = build_notification_text({
        "trust_state": "Untrusted",
        "trust_score": 75,
        "batch_id": 42,
        "failed_count": 1,
        "checks": [{
            "check_key": "payment_order_reconciliation",
            "passed": False,
            "severity": "critical",
            "message": "Successful payments do not reconcile to completed order amounts.",
        }],
    })
    assert "Untrusted" in message
    assert "batch 42" in message
    assert "[CRITICAL] payment_order_reconciliation" in message
    assert "do not reconcile" in message
    assert "\\n" in message
    assert "\\\\n" not in message


def test_notification_limits_detail_and_reports_remaining_failures():
    checks = [
        {"check_key": f"check_{i}", "passed": False, "severity": "warning", "message": "Failed."}
        for i in range(7)
    ]
    message = build_notification_text({"checks": checks, "failed_count": 7})
    assert message.count("[WARNING]") == 5
    assert "2 additional failed checks" in message


def test_clean_notification_says_all_checks_passed():
    message = build_notification_text({
        "trust_state": "Healthy",
        "trust_score": 100,
        "batch_id": 9,
        "failed_count": 0,
        "checks": [{"check_key": "payment_health", "passed": True}],
    })
    assert "Healthy" in message
    assert "All evaluated quality checks passed" in message


def test_failure_notification_includes_step_run_and_actionable_error():
    from metricguard.orchestration import build_failure_notification_text

    message = build_failure_notification_text(
        "transform_daily_batch", "run-123", "dbt build exited with status 1"
    )
    assert "pipeline FAILED" in message
    assert "transform_daily_batch" in message
    assert "run-123" in message
    assert "dbt build exited with status 1" in message
    assert "retry or backfill" in message
    assert "\\n" in message
    assert "\\\\n" not in message


def test_failure_notification_bounds_long_error_text():
    from metricguard.orchestration import build_failure_notification_text

    message = build_failure_notification_text("ingest_daily_batch", "run-456", "x" * 900)
    error_line = next(line for line in message.splitlines() if line.startswith("Error:"))
    assert len(error_line.removeprefix("Error: ")) == 500


def test_webhook_notification_posts_message_and_returns_status(monkeypatch):
    calls = []

    def fake_post(url, json, timeout):
        calls.append((url, json, timeout))
        return SimpleNamespace(status_code=204, raise_for_status=lambda: None)

    monkeypatch.setattr("metricguard.orchestration.requests.post", fake_post)
    status = send_webhook_notification("https://hooks.example/test", "MetricGuard Healthy", timeout=7)

    assert status == 204
    assert calls == [("https://hooks.example/test", {"text": "MetricGuard Healthy"}, 7)]


def test_webhook_notification_propagates_delivery_errors(monkeypatch):
    def fake_post(url, json, timeout):
        raise requests.Timeout("webhook timed out")

    monkeypatch.setattr("metricguard.orchestration.requests.post", fake_post)
    with pytest.raises(requests.Timeout, match="timed out"):
        send_webhook_notification("https://hooks.example/test", "failure alert")
