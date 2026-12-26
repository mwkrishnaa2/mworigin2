import redis

from app.core.config import Settings, settings
from app.core.readiness import database_ready, readiness_payload, redis_ready


def test_database_readiness_passes_for_test_database():
    ready, detail = database_ready()
    assert ready is True
    assert detail == "ok"


def test_redis_readiness_is_not_required_in_development(monkeypatch):
    monkeypatch.setattr(settings, "environment", "development")
    monkeypatch.setattr(settings, "redis_url", "")
    ready, detail = redis_ready()
    assert ready is True
    assert detail == "not_required"


def test_redis_readiness_reports_connection_failure(monkeypatch):
    monkeypatch.setattr(settings, "redis_url", "redis://127.0.0.1:1/0")
    ready, detail = redis_ready()
    assert ready is False
    assert detail


def test_readiness_payload_contains_database_and_redis(monkeypatch):
    monkeypatch.setattr(settings, "redis_url", "")
    monkeypatch.setattr(settings, "environment", "development")
    payload = readiness_payload()
    assert payload["status"] == "ready"
    assert payload["dependencies"]["database"]["status"] == "ready"
    assert payload["dependencies"]["redis"]["status"] == "ready"


def test_ready_endpoint_is_503_when_dependency_is_down(client, monkeypatch):
    monkeypatch.setattr("app.core.readiness.redis_ready", lambda: (False, "ConnectionError"))
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["dependencies"]["redis"]["detail"] == "ConnectionError"


def test_ready_endpoint_is_200_when_dependencies_are_ready(client, monkeypatch):
    monkeypatch.setattr("app.core.readiness.database_ready", lambda: (True, "ok"))
    monkeypatch.setattr("app.core.readiness.redis_ready", lambda: (True, "ok"))
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_health_remains_liveness_only(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_production_settings_require_readiness_configuration():
    common = {
        "environment": "production",
        "secret_key": "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6",
        "redis_url": "redis://redis:6379/0",
        "cookie_secure": True,
        "require_external_order_signature": True,
        "database_url": "postgresql+psycopg://minuteway:secret@db:5432/minuteway",
        "public_base_url": "https://example.com",
        "cors_origins": "https://example.com",
        "trusted_proxy_cidrs": "172.16.0.0/12",
    }

    assert Settings(**common).environment == "production"

    for field, value in (
        ("redis_url", ""),
        ("cookie_secure", False),
        ("require_external_order_signature", False),
        ("database_url", "sqlite:///./production.db"),
        ("public_base_url", "http://example.com"),
        ("cors_origins", "*"),
        ("trusted_proxy_cidrs", ""),
    ):
        invalid = dict(common)
        invalid[field] = value
        try:
            Settings(**invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"production setting {field} unexpectedly passed")
