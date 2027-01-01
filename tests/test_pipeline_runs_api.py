"""Pipeline run-history API regression tests."""
from fastapi.testclient import TestClient

from metricguard import api


def test_pipeline_runs_returns_operational_failure_context(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    expected = [{
        "run_id": "run-123",
        "job_name": "metricguard_daily_job",
        "status": "FAILURE",
        "started_at": "2026-12-24T02:37:00Z",
        "finished_at": "2026-12-24T02:38:00Z",
        "failed_step": "build_dbt",
        "error": "dbt test failed: revenue reconciliation",
        "updated_at": "2026-12-24T02:38:00Z",
    }]
    calls = []

    def fake_query(sql, params=()):
        calls.append((sql, params))
        return expected

    monkeypatch.setattr(api, "query", fake_query)
    response = TestClient(api.app).get(
        "/pipeline/runs?limit=12",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
    )

    assert response.status_code == 200
    assert response.json() == expected
    assert "failed_step" in calls[0][0]
    assert "error" in calls[0][0]
    assert calls[0][1] == (12,)


def test_pipeline_runs_requires_read_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).get("/pipeline/runs")
    assert response.status_code == 401


def test_pipeline_runs_clamps_limit(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    calls = []

    def fake_query(sql, params=()):
        calls.append(params)
        return []

    monkeypatch.setattr(api, "query", fake_query)
    client = TestClient(api.app)
    headers = {"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"}

    assert client.get("/pipeline/runs?limit=500", headers=headers).status_code == 200
    assert client.get("/pipeline/runs?limit=0", headers=headers).status_code == 200
    assert calls == [(100,), (1,)]
