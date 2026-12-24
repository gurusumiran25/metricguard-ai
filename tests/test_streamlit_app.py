"""Offline Streamlit dashboard smoke test using deterministic API fixtures."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


class FakeResponse:
    def __init__(self, payload, ok=True):
        self._payload = payload
        self.ok = ok

    def json(self):
        return self._payload

    def raise_for_status(self):
        if not self.ok:
            raise AssertionError("Unexpected unsuccessful fixture response")


def test_dashboard_renders_without_live_api(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "dashboard-test-token")
    def fake_get(url, *args, **kwargs):
        if url.endswith("/batches"):
            return FakeResponse([{
                "batch_id": 7,
                "business_date": "2026-12-22",
                "scenario": "clean",
                "trust_score": 100,
                "trust_state": "Healthy",
            }])
        if url.endswith("/kpis/7"):
            return FakeResponse({
                "net_revenue": 12500.50,
                "orders_placed": 25,
                "payment_failure_rate": 0.04,
                "session_conversion_rate": 0.12,
                "completed_orders": 23,
            })
        if url.endswith("/quality/7"):
            return FakeResponse([])
        if url.endswith("/sales/category/7"):
            return FakeResponse([{
                "category": "Electronics",
                "gross_order_value": 12500.50,
            }])
        if url.endswith("/sales/city/7"):
            return FakeResponse([{
                "city": "Hyderabad",
                "gross_order_value": 12500.50,
            }])
        if url.endswith("/incidents"):
            return FakeResponse([])
        if url.endswith("/pipeline/runs?limit=50"):
            return FakeResponse([{
                "run_id": "dashboard-run-001",
                "job_name": "metricguard_daily_pipeline",
                "status": "failed",
                "started_at": "2026-12-24T08:07:00+05:30",
                "finished_at": "2026-12-24T08:08:00+05:30",
                "failed_step": "transform_daily_batch",
                "error": "Fixture failure context",
                "updated_at": "2026-12-24T08:08:00+05:30",
            }])
        raise AssertionError(f"Unexpected dashboard API request: {url}")

    monkeypatch.setattr("requests.get", fake_get)
    app_path = Path(__file__).resolve().parents[1] / "streamlit_app.py"
    # Importing pandas/Streamlit and rendering all dashboard tabs can exceed AppTest's 3s default.
    # Keep this deterministic offline test bounded, but allow a realistic cold-start window.
    app = AppTest.from_file(app_path).run(timeout=15)

    assert not app.exception
    assert any("MetricGuard AI" in item.value for item in app.title)
    assert any("Executive overview" in item.value for item in app.subheader)
    assert any("Governed KPI evidence" in item.value for item in app.subheader)
    assert any("Sales breakdown" in item.value for item in app.subheader)
    assert any("Quality and trust" in item.value for item in app.subheader)
    assert any("Incident centre" in item.value for item in app.subheader)
    assert any("Pipeline operations" in item.value for item in app.subheader)
    assert any("MetricGuard AI assistant" in item.value for item in app.subheader)
    assert any("Recorded runs" in item.label for item in app.metric)
    assert any("transform_daily_batch" in str(item.value) for item in app.dataframe)
