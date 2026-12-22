"""API authentication regression tests."""
from fastapi.testclient import TestClient

from metricguard import api


def test_health_remains_public(monkeypatch):
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"ok": 1}])
    response = TestClient(api.app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_protected_route_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "test-token")
    response = TestClient(api.app).get("/batches")
    assert response.status_code == 401
    assert response.headers.get("www-authenticate") == "Bearer"


def test_protected_route_rejects_invalid_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "test-token")
    response = TestClient(api.app).get("/batches", headers={"Authorization": "Bearer wrong"})
    assert response.status_code == 401


def test_protected_route_accepts_valid_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "test-token")
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"batch_id": 9}])
    response = TestClient(api.app).get("/batches", headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 200
    assert response.json() == [{"batch_id": 9}]


def test_missing_server_token_fails_closed(monkeypatch):
    monkeypatch.delenv("METRICGUARD_API_TOKEN", raising=False)
    response = TestClient(api.app).get("/batches")
    assert response.status_code == 503
