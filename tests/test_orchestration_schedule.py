"""Dagster schedule and alert contract tests."""
from types import SimpleNamespace

import pytest
import requests
from dagster import DefaultScheduleStatus
from metricguard.orchestration import (
    build_notification_text,
    daily_schedule,
    deliver_failure_notification,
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
    assert "\n" in message
    assert "\\n" not in message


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
    assert "\n" in message
    assert "\\n" not in message


def test_failure_notification_redacts_credentials_and_urls():
    from metricguard.orchestration import build_failure_notification_text

    message = build_failure_notification_text(
        "ingest_daily_batch",
        "run-secret-check",
        "request failed at https://hooks.example/secret-token?token=abc123 "
        "Authorization: Bearer bearer-secret access_token=access-secret "
        "password=hunter2",
    )

    assert "[REDACTED_URL]" in message
    assert "Authorization: [REDACTED]" in message
    assert "access_token=[REDACTED]" in message
    assert "password=[REDACTED]" in message
    for secret in ("secret-token", "abc123", "bearer-secret", "access-secret", "hunter2"):
        assert secret not in message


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



def _failure_context():
    logs = []
    return SimpleNamespace(
        op=SimpleNamespace(name="transform_daily_batch"),
        run_id="run-failure-789",
        op_exception=RuntimeError("dbt build failed"),
        log=SimpleNamespace(
            warning=lambda message: logs.append(("warning", message)),
            error=lambda message: logs.append(("error", message)),
        ),
    ), logs


def test_failure_delivery_sends_actionable_alert(monkeypatch):
    context, logs = _failure_context()
    calls = []

    def fake_send(webhook, message, timeout):
        calls.append((webhook, message, timeout))
        return 204

    monkeypatch.setattr("metricguard.orchestration.send_webhook_notification", fake_send)

    assert deliver_failure_notification(context, "https://hooks.example/fail") is True
    assert len(calls) == 1
    assert calls[0][0] == "https://hooks.example/fail"
    assert calls[0][2] == 10
    assert "transform_daily_batch" in calls[0][1]
    assert "run-failure-789" in calls[0][1]
    assert "dbt build failed" in calls[0][1]
    assert logs == []


def test_failure_delivery_without_webhook_logs_and_skips(monkeypatch):
    context, logs = _failure_context()

    def unexpected_send(*args, **kwargs):
        raise AssertionError("Webhook must not be called without configuration")

    monkeypatch.setattr("metricguard.orchestration.send_webhook_notification", unexpected_send)

    assert deliver_failure_notification(context, None) is False
    assert logs and logs[0][0] == "warning"
    assert "no alert webhook is configured" in logs[0][1]


def test_failure_delivery_error_does_not_mask_pipeline_failure(monkeypatch):
    context, logs = _failure_context()

    def failed_send(webhook, message, timeout):
        raise RuntimeError("request failed for https://hooks.example/secret-token")

    monkeypatch.setattr("metricguard.orchestration.send_webhook_notification", failed_send)

    assert deliver_failure_notification(context, "https://hooks.example/secret-token") is False
    assert logs and logs[0][0] == "error"
    assert "RuntimeError" in logs[0][1]
    assert "webhook details were omitted" in logs[0][1]
    assert "secret-token" not in logs[0][1]
    assert "request failed" not in logs[0][1]
    assert str(context.op_exception) == "dbt build failed"


def test_run_history_persistence_is_best_effort(monkeypatch):
    from metricguard.orchestration import _record_run_event
    calls = []

    class FakeConnection:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def execute(self, sql, params): calls.append((sql, params))

    monkeypatch.setattr("metricguard.orchestration.psycopg.connect", lambda url: FakeConnection())
    monkeypatch.setattr("metricguard.orchestration.database_url", lambda: "postgresql://test")
    assert _record_run_event("run-1", "metricguard_daily_pipeline", "running") is True
    assert calls[0][1][:3] == ("run-1", "metricguard_daily_pipeline", "running")


def test_run_history_failure_does_not_escape(monkeypatch):
    from metricguard.orchestration import _record_run_event
    monkeypatch.setattr("metricguard.orchestration.psycopg.connect", lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("db down")))
    assert _record_run_event("run-2", "metricguard_daily_pipeline", "failed", "dbt", "failed") is False


def test_pipeline_job_tracks_start_and_completion():
    from metricguard.orchestration import metricguard_daily_pipeline
    names = {node.name for node in metricguard_daily_pipeline.graph.node_defs}
    assert "start_pipeline_run" in names
    assert "complete_pipeline_run" in names


def test_failure_hook_records_failed_step_and_attempts_notification(monkeypatch):
    context, _ = _failure_context()
    recorded = []
    delivered = []

    monkeypatch.setattr(
        "metricguard.orchestration._record_run_event",
        lambda *args: recorded.append(args) or True,
    )
    monkeypatch.setattr(
        "metricguard.orchestration.deliver_failure_notification",
        lambda supplied_context, webhook: delivered.append((supplied_context, webhook)) or True,
    )
    monkeypatch.setenv("METRICGUARD_ALERT_WEBHOOK_URL", "https://hooks.example/fail")

    notify_pipeline_failure.decorated_fn(context)

    assert recorded == [(
        "run-failure-789",
        "metricguard_daily_pipeline",
        "failed",
        "transform_daily_batch",
        "dbt build failed",
    )]
    assert delivered == [(context, "https://hooks.example/fail")]


def test_failure_hook_redacts_credentials_before_persisting_run_error(monkeypatch):
    context, _ = _failure_context()
    context.op_exception = RuntimeError(
        "request failed at https://hooks.example/secret-token?token=abc123 "
        "password=hunter2"
    )
    recorded = []

    monkeypatch.setattr(
        "metricguard.orchestration._record_run_event",
        lambda *args: recorded.append(args) or True,
    )
    monkeypatch.setattr(
        "metricguard.orchestration.deliver_failure_notification",
        lambda supplied_context, webhook: False,
    )
    monkeypatch.delenv("METRICGUARD_ALERT_WEBHOOK_URL", raising=False)

    from metricguard.orchestration import safe_failure_error
    notify_pipeline_failure.decorated_fn(context)

    persisted_error = recorded[0][4]
    assert persisted_error == (
        "request failed at [REDACTED_URL] password=[REDACTED]"
    )
    assert "secret-token" not in persisted_error
    assert "abc123" not in persisted_error
    assert "hunter2" not in persisted_error
    assert safe_failure_error(None) is None


def test_safe_failure_error_redacts_bearer_and_scoped_credentials():
    from metricguard.orchestration import safe_failure_error

    message = safe_failure_error(
        "Authorization: Bearer eyJhbGciOiJsecret "
        "access_token=access-secret refresh-token:refresh-secret "
        "client_secret=client-secret"
    )

    assert message == (
        "Authorization: [REDACTED] "
        "access_token=[REDACTED] refresh-token:[REDACTED] "
        "client_secret=[REDACTED]"
    )
    for secret in (
        "eyJhbGciOiJsecret",
        "access-secret",
        "refresh-secret",
        "client-secret",
    ):
        assert secret not in message


def test_failure_hook_keeps_run_failure_recording_best_effort(monkeypatch):
    context, _ = _failure_context()
    delivered = []

    monkeypatch.setattr(
        "metricguard.orchestration._record_run_event",
        lambda *args: False,
    )
    monkeypatch.setattr(
        "metricguard.orchestration.deliver_failure_notification",
        lambda supplied_context, webhook: delivered.append(webhook) or False,
    )
    monkeypatch.delenv("METRICGUARD_ALERT_WEBHOOK_URL", raising=False)

    notify_pipeline_failure.decorated_fn(context)

    assert delivered == [None]



def test_success_notification_redacts_credentials_and_bounds_untrusted_check_text():
    message = build_notification_text({
        "trust_state": "At Risk",
        "trust_score": 88,
        "batch_id": 52,
        "failed_count": 1,
        "checks": [{
            "check_key": "api_token=key-secret",
            "passed": False,
            "severity": "high",
            "message": (
                "Failed at https://hooks.example/private?token=url-secret "
                "password=db-secret Authorization: Bearer bearer-secret "
                + "x" * 400
            ),
        }],
    })

    assert "api_token=[REDACTED]" in message
    assert "[REDACTED_URL]" in message
    assert "password=[REDACTED]" in message
    assert "Authorization: [REDACTED]" in message
    for secret in ("key-secret", "url-secret", "db-secret", "bearer-secret"):
        assert secret not in message
    evidence_line = next(line for line in message.splitlines() if line.startswith("- [HIGH]"))
    assert len(evidence_line) < 450
