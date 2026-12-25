"""Dagster run lifecycle persistence and observability regression tests."""
from dagster import build_op_context

from metricguard import orchestration


def test_start_pipeline_run_records_running_state(monkeypatch):
    calls = []
    monkeypatch.setattr(
        orchestration,
        "_record_run_event",
        lambda *args: calls.append(args) or True,
    )
    context = build_op_context()

    result = orchestration.start_pipeline_run(context)

    assert result == context.run_id
    assert calls == [(
        context.run_id,
        "metricguard_daily_pipeline",
        "running",
    )]


def test_start_pipeline_run_continues_when_history_is_unavailable(monkeypatch, capsys):
    monkeypatch.setattr(orchestration, "_record_run_event", lambda *args: False)
    context = build_op_context()

    assert orchestration.start_pipeline_run(context) == context.run_id
    assert "continuing without it" in capsys.readouterr().err


def test_complete_pipeline_run_records_success_state(monkeypatch):
    calls = []
    monkeypatch.setattr(
        orchestration,
        "_record_run_event",
        lambda *args: calls.append(args) or True,
    )
    context = build_op_context()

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


def test_complete_pipeline_run_warns_if_success_history_cannot_be_updated(monkeypatch, capsys):
    monkeypatch.setattr(orchestration, "_record_run_event", lambda *args: False)
    context = build_op_context()

    result = orchestration.complete_pipeline_run(
        context,
        {"sent": False, "reason": "webhook_not_configured"},
        "dagster-run-complete-2",
    )

    assert result["status"] == "succeeded"
    assert "run-history status could not be updated" in capsys.readouterr().err
