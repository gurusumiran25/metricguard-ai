"""API authentication regression tests."""
from fastapi.testclient import TestClient

from metricguard import api


def test_health_remains_public(monkeypatch):
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"ok": 1}])
    response = TestClient(api.app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_liveness_is_public_and_does_not_depend_on_database(monkeypatch):
    def unavailable_database(sql, params=()):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(api, "query", unavailable_database)
    response = TestClient(api.app).get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive", "service": "metricguard-api"}


def test_protected_route_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).get("/batches")
    assert response.status_code == 401
    assert response.headers.get("www-authenticate") == "Bearer"


def test_protected_route_rejects_invalid_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).get("/batches", headers={"Authorization": "Bearer wrong"})
    assert response.status_code == 401


def test_protected_route_accepts_valid_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"batch_id": 9}])
    response = TestClient(api.app).get("/batches", headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"})
    assert response.status_code == 200
    assert response.json() == [{"batch_id": 9}]


def test_short_server_token_fails_closed(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "too-short")
    response = TestClient(api.app).get("/batches")
    assert response.status_code == 503
    assert "32 random bytes" in response.json()["detail"]


def test_short_admin_token_fails_closed(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "too-short")
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
    )
    assert response.status_code == 503
    assert "32 random bytes" in response.json()["detail"]


def test_missing_server_token_fails_closed(monkeypatch):
    monkeypatch.delenv("METRICGUARD_API_TOKEN", raising=False)
    response = TestClient(api.app).get("/batches")
    assert response.status_code == 503


def test_read_token_cannot_mutate_incidents(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "admin-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
    )
    assert response.status_code == 403


def test_admin_token_can_reach_incident_mutation(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "admin-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setattr(api, "query", lambda sql, params=(): [{"incident_id": 42, "status": "acknowledged"}])
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer admin-token-for-unit-tests-0123456789abcdef0123456789"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "acknowledged"


def test_identical_read_and_admin_tokens_fail_closed(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "shared-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "shared-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer shared-token-for-unit-tests-0123456789abcdef0123456789"},
    )
    assert response.status_code == 503
    assert response.json() == {"detail": "Admin authorization is not configured safely; use distinct tokens generated from at least 32 random bytes."}


def test_missing_admin_token_fails_closed(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.delenv("METRICGUARD_ADMIN_TOKEN", raising=False)
    response = TestClient(api.app).post(
        "/incidents/42/acknowledge",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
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
        "/pipeline/runs": api.require_api_token,
    }
    framework_docs = {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}
    routes = {
        route.path: route
        for route in api.app.routes
        if isinstance(route, APIRoute) and route.path not in framework_docs
    }

    assert set(routes) == set(protected) | {"/health", "/health/live"}
    assert routes["/health"].dependant.dependencies == []
    assert routes["/health/live"].dependant.dependencies == []
    for path, expected_dependency in protected.items():
        declared = {dependency.call for dependency in routes[path].dependant.dependencies}
        assert expected_dependency in declared, f"{path} is missing its required auth dependency"


def test_copilot_fallback_returns_plain_language_bullets(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    def fake_query(sql, params=()):
        normalized_sql = " ".join(sql.lower().split())
        if "from ops.ingestion_batches" in normalized_sql:
            return [{
                "batch_id": 16,
                "business_date": "2026-12-22",
                "scenario": "null_customer_id",
                "loaded_at": "2026-12-23T17:35:32Z",
                "trust_score": 92,
                "trust_state": "At Risk",
                "failed_count": 1,
            }]
        if "mart_daily_kpis" in normalized_sql:
            return [{
                "net_revenue": 549676.75,
                "orders_placed": 72,
                "completed_orders": 72,
                "payment_failure_rate": 0,
                "session_conversion_rate": 0.6,
                "average_order_value": 7797.8055,
                "successful_refund_amount": 11765.75,
            }]
        if "quality.check_results" in normalized_sql:
            return [{
                "check_key": "unknown_customer_reference",
                "severity": "high",
                "passed": False,
                "message": "One or more orders reference a missing customer.",
                "observed_value": 1,
            }]
        raise AssertionError(f"Unexpected query: {sql}")

    monkeypatch.setattr(api, "query", fake_query)
    response = TestClient(api.app).post(
        "/copilot/ask",
        headers={"Authorization": "Bearer read-token-for-unit-tests-0123456789abcdef0123456789"},
        json={"question": "Explain this batch in simple terms", "batch_id": 16},
    )

    assert response.status_code == 200
    payload = response.json()
    answer = payload["answer"]
    assert payload["provider"] == "evidence-fallback"
    assert payload["evidence"]["kpis"] is not None
    assert "### 1. Overall status" in answer
    assert "### 2. Business performance" in answer
    assert "### 3. Data-quality risks" in answer
    assert "### 4. Recommended actions" in answer
    assert "### 5. Evidence and scope" in answer
    assert "₹5,49,676.75" in answer
    assert "60.0%" in answer
    assert "missing customer" in answer
    assert "{" not in answer
    assert "OPENAI_API_KEY" not in answer


def test_health_returns_generic_503_when_database_is_unavailable(monkeypatch):
    def unavailable_database(sql, params=()):
        raise RuntimeError("postgresql://user:secret@db.internal failed")

    monkeypatch.setattr(api, "query", unavailable_database)
    response = TestClient(api.app).get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
    assert "secret" not in response.text
    assert "db.internal" not in response.text


def test_admin_route_rejects_wrong_admin_token(monkeypatch):
    monkeypatch.setenv("METRICGUARD_API_TOKEN", "read-token-for-unit-tests-0123456789abcdef0123456789")
    monkeypatch.setenv("METRICGUARD_ADMIN_TOKEN", "correct-admin-token-for-unit-tests-0123456789abcdef0123456789")
    response = TestClient(api.app).post(
        "/quality/16/evaluate",
        headers={"Authorization": "Bearer incorrect-admin-token-for-unit-tests-0123456789abcdef0123456789"},
    )

    assert response.status_code == 403
    assert response.headers.get("www-authenticate") == "Bearer"
