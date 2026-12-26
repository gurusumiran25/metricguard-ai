"""Regression tests for safe, actionable Dagster notification payloads."""

from metricguard.orchestration import (
    build_failure_notification_text,
    build_notification_text,
)


def test_failure_notification_redacts_secrets_but_keeps_actionable_context():
    message = build_failure_notification_text(
        "transform_daily_batch",
        "run-123",
        "dbt build failed: api_token=top-secret at https://hooks.example.test/private",
    )

    assert "MetricGuard daily pipeline FAILED" in message
    assert "Failed step: transform_daily_batch" in message
    assert "dbt build failed" in message
    assert "api_token=[REDACTED]" in message
    assert "top-secret" not in message
    assert "hooks.example.test" not in message
    assert "retry or backfill" in message


def test_quality_notification_redacts_failed_check_details():
    message = build_notification_text(
        {
            "trust_state": "Untrusted",
            "trust_score": 0,
            "batch_id": "batch-123",
            "failed_count": 1,
            "checks": [
                {
                    "passed": False,
                    "severity": "critical",
                    "check_key": "payment_api_token=private-value",
                    "message": "Reconciliation failed; client_secret=hidden-value",
                }
            ],
        }
    )

    assert "MetricGuard Untrusted" in message
    assert "score 0" in message
    assert "batch-123" in message
    assert "Failed checks: 1" in message
    assert "payment_api_token=[REDACTED]" in message
    assert "client_secret=[REDACTED]" in message
    assert "private-value" not in message
    assert "hidden-value" not in message


def test_quality_notification_limits_failed_check_details_to_five():
    checks = [
        {
            "passed": False,
            "severity": "warning",
            "check_key": f"check_{index}",
            "message": f"failure_{index}",
        }
        for index in range(7)
    ]

    message = build_notification_text(
        {
            "trust_state": "At Risk",
            "trust_score": 75,
            "batch_id": "batch-many",
            "failed_count": 7,
            "checks": checks,
        }
    )

    assert "check_0" in message
    assert "check_4" in message
    assert "check_5" not in message
    assert "check_6" not in message
    assert "2 additional failed checks" in message
