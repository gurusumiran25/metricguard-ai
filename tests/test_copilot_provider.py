"""Regression tests for optional AI-provider success and fallback behavior."""
import sys
import types

from fastapi.testclient import TestClient

from metricguard import api


def _stub_evidence_queries(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    batch = {
        "batch_id": 21,
        "business_date": "2026-12-25",
        "scenario": "clean",
        "loaded_at": "2026-12-25T08:10:00Z",
        "trust_score": 100,
        "trust_state": "Healthy",
        "failed_count": 0,
    }
    kpis = {
        "net_revenue": 1200,
        "orders_placed": 4,
        "completed_orders": 4,
        "payment_failure_rate": 0,
        "session_conversion_rate": 0.25,
        "average_order_value": 300,
        "successful_refund_amount": 0,
    }

    def fake_query(sql, params=()):
        normalized = " ".join(sql.lower().split())
        if "from ops.ingestion_batches" in normalized:
            return [batch]
        if "mart_daily_kpis" in normalized:
            return [kpis]
        if "quality.check_results" in normalized:
            return []
        raise AssertionError(f"Unexpected query: {sql}")

    monkeypatch.setattr(api, "query", fake_query)


def _ask():
    return TestClient(api.app).post(
        "/copilot/ask",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
        json={"question": "Summarize this batch", "batch_id": 21},
    )


def test_copilot_uses_openai_answer_when_provider_succeeds(monkeypatch):
    _stub_evidence_queries(monkeypatch)
    captured = {}

    class FakeResponses:
        def create(self, **kwargs):
            captured.update(kwargs)
            return types.SimpleNamespace(output_text=(
                "### Overall status\\n- The batch is Healthy."
            ))

    fake_module = types.SimpleNamespace(
        OpenAI=lambda: types.SimpleNamespace(responses=FakeResponses())
    )
    monkeypatch.setitem(sys.modules, "openai", fake_module)

    response = _ask()

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "openai"
    assert payload["answer"] == "### Overall status\\n- The batch is Healthy."
    assert payload["evidence"]["batch"]["batch_id"] == 21
    assert "simple, professional language" in captured["instructions"]
    assert "Never generate or execute SQL" in captured["instructions"]
    assert "Selected batch evidence" in captured["input"]


def test_copilot_falls_back_when_provider_returns_empty_answer(monkeypatch):
    _stub_evidence_queries(monkeypatch)

    class FakeResponses:
        def create(self, **kwargs):
            return types.SimpleNamespace(output_text="  ")

    monkeypatch.setitem(
        sys.modules,
        "openai",
        types.SimpleNamespace(
            OpenAI=lambda: types.SimpleNamespace(responses=FakeResponses())
        ),
    )

    response = _ask()

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "evidence-fallback"
    assert "### 1. Overall status" in payload["answer"]
    assert "### 5. Evidence and scope" in payload["answer"]


def test_copilot_falls_back_when_provider_raises(monkeypatch):
    _stub_evidence_queries(monkeypatch)

    class FakeResponses:
        def create(self, **kwargs):
            raise RuntimeError("simulated provider outage")

    monkeypatch.setitem(
        sys.modules,
        "openai",
        types.SimpleNamespace(
            OpenAI=lambda: types.SimpleNamespace(responses=FakeResponses())
        ),
    )

    response = _ask()

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "evidence-fallback"
    assert "### 1. Overall status" in payload["answer"]
    assert "### 3. Data-quality risks" in payload["answer"]
