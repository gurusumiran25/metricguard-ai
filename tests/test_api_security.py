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


def test_read_token_cannot_mutate_incidents(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "admin-token")
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer read-token"},
    )
    assert response.status_code == 403


def test_admin_token_can_reach_incident_mutation(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "admin-token")
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"incident_id": 42, "status": "acknowledged"}])
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer admin-token"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "acknowledged"


def test_missing_admin_token_fails_closed(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token")
    monkeypatch.delenv("METRICGUARD_ADMIN_TOKEN", raising=False)
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer read-token"},
    )
    assert response.status_code == 503


def test_every_non_health_route_declares_an_auth_dependency():
    """Prevent newly added API routes from silently becoming public."""
    from fastapi.routing import APIRoute

    protected = {
        "/batches": api.require_api_token,
        "/kpis/{batch_id}": api.require_api_token,
        "/sales/category/{batch_id}": api.require_api_token,
        "/sales/city/{batch_id}": api.require_api_token,
        "/quality/{batch_id}": api.require_api_token,
        "/quality/{batch_id}/evaluate": api.require_admin_token,
        "/incidents": api.require_api_token,
        "/incidents/{incident_id}/acknowledge": api.require_admin_token,
        "/incidents/{incident_id}/resolve": api.require_admin_token,
        "/copilot/ask": api.require_api_token,
    }
    framework_docs = {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}
    routes = {
        route.path: route
        for route in api.app.routes
        if isinstance(route, APIRoute) and route.path not in framework_docs
    }

    assert set(routes) == set(protected) | {"/health"}
    assert routes["/health"].dependant.dependencies == []
    for path, expected_dependency in protected.items():
        declared = {dependency.call for dependency in routes[path].dependant.dependencies}
        assert expected_dependency in declared, f"{path} is missing its required auth dependency"
