"""Dagster run lifecycle persistence and observability regression tests."""
from types import SimpleNamespace

from metricguard import orchestration


def test_start_pipeline_run_records_running_state(monkeypatch):
    calls = []
    monkeypatch.setattr(
        orchestration,
        "_record_run_event",
        lambda *args: calls.append(args) or True,
    )
    context = SimpleNamespace(
        run_id="dagster-run-start-1",
        log=SimpleNamespace(warning=lambda message: None),
    )

    result = orchestration.start_pipeline_run(context)

    assert result == "dagster-run-start-1"
    assert calls == [(
        "dagster-run-start-1",
        "metricguard_daily_pipeline",
        "running",
    )]


def test_start_pipeline_run_continues_when_history_is_unavailable(monkeypatch):
    warnings = []
    monkeypatch.setattr(orchestration, "_record_run_event", lambda *args: False)
    context = SimpleNamespace(
        run_id="dagster-run-start-2",
        log=SimpleNamespace(warning=warnings.append),
    )

    assert orchestration.start_pipeline_run(context) == "dagster-run-start-2"
    assert len(warnings) == 1
    assert "continuing without it" in warnings[0]


def test_complete_pipeline_run_records_success_state(monkeypatch):
    calls = []
    monkeypatch.setattr(
        orchestration,
        "_record_run_event",
        lambda *args: calls.append(args) or True,
    )
    context = SimpleNamespace(
        log=SimpleNamespace(warning=lambda message: None),
    )

    result = orchestration.complete_pipeline_run(
        context,
        {"sent": True, "status_code": 204},
        "dagster-run-complete-1",
    )

    assert result == {
        "run_id": "dagster-run-complete-1",
        "status": "succeeded",
    }
    assert calls == [(
        "dagster-run-complete-1",
        "metricguard_daily_pipeline",
        "succeeded",
    )]


def test_complete_pipeline_run_warns_if_success_history_cannot_be_updated(monkeypatch):
    warnings = []
    monkeypatch.setattr(orchestration, "_record_run_event", lambda *args: False)
    context = SimpleNamespace(log=SimpleNamespace(warning=warnings.append))

    result = orchestration.complete_pipeline_run(
        context,
        {"sent": False, "reason": "webhook_not_configured"},
        "dagster-run-complete-2",
    )

    assert result["status"] == "succeeded"
    assert len(warnings) == 1
    assert "run-history status could not be updated" in warnings[0]
