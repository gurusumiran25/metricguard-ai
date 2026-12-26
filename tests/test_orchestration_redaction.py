"""Credential-redaction regression tests for Dagster run history and alerts."""

import pytest

from metricguard.orchestration import safe_failure_error


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("password=hunter2", "password=[REDACTED]"),
        ("api_token=key-secret", "api_token=[REDACTED]"),
        ("client_secret:super-secret", "client_secret:[REDACTED]"),
        ("Authorization: Bearer abc.def.ghi", "Authorization: [REDACTED]"),
        ("Bearer abc.def.ghi", "Bearer [REDACTED]"),
        (
            "postgresql://metricguard:private-pass@db:5432/metricguard",
            "[REDACTED_URL]",
        ),
        ("request failed at https://hooks.example.test/services/secret", "[REDACTED_URL]"),
        ("redis://cache-user:redis-pass@cache.internal:6379/0", "[REDACTED_URL]"),
        ("mongodb+srv://app:db-pass@cluster.example/db?authSource=admin", "[REDACTED_URL]"),
        ("amqps://worker:queue-pass@broker.internal/vhost", "[REDACTED_URL]"),
        ("mysql://reporter:sql-pass@db.internal:3306/warehouse", "[REDACTED_URL]"),
    ],
)
def test_safe_failure_error_redacts_credentials_and_secret_urls(raw, expected):
    result = safe_failure_error(raw)

    assert expected in result
    for secret in ("hunter2", "key-secret", "super-secret", "abc.def.ghi", "private-pass", "/services/secret"):
        assert secret not in result


def test_safe_failure_error_preserves_non_sensitive_diagnostic_context():
    result = safe_failure_error("dbt build failed: relation analytics_gold.mart_daily_kpis missing")

    assert result == "dbt build failed: relation analytics_gold.mart_daily_kpis missing"


def test_safe_failure_error_bounds_persisted_message_length():
    result = safe_failure_error("diagnostic " + ("x" * 2000))

    assert len(result) == 1000


def test_safe_failure_error_handles_none():
    assert safe_failure_error(None) is None
