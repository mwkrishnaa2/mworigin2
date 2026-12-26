import socket
import hashlib
import hmac
from pathlib import Path
from ipaddress import ip_address

import pytest
import redis
from fastapi import Request
from httpcore._backends.sync import SyncBackend

from app.core.config import Settings, settings
from app.core.errors import RateLimited, ServiceUnavailable, ValidationError
from app.core.rate_limit import SlidingWindowLimiter, client_key
from app.core.webhook_urls import parse_webhook_url
from app.schemas.models import AppInstallIn, AppInstallationUpdateIn, WebhookCreateIn
from app.services import safe_webhooks
from app.services.safe_webhooks import PinnedSyncBackend, resolve_public_addresses
from app.services.tasks import _signed_webhook_envelope


def test_production_settings_reject_weak_secret():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(environment="production", secret_key="short")
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(environment="production", secret_key="")
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(
            environment="production",
            secret_key="change-me-in-production-please-use-a-long-random-secret",
        )


def test_development_settings_accept_local_development_secret():
    settings_value = Settings(environment="development")
    assert settings_value.secret_key

def test_production_settings_reject_low_entropy_secret():
    with pytest.raises(ValueError, match="insufficient entropy"):
        Settings(environment="production", secret_key="A" * 32)
    with pytest.raises(ValueError, match="insufficient entropy"):
        Settings(environment="production", secret_key="aaaaaaaaaa1111111111111111111111")


def test_production_settings_accept_generated_entropy_secret():
    import secrets
    secret = secrets.token_urlsafe(48)
    settings_value = Settings(
        environment="production",
        secret_key=secret,
        redis_url="redis://redis:6379/0",
        cookie_secure=True,
        require_external_order_signature=True,
        database_url="postgresql+psycopg://minuteway:secret@db:5432/minuteway",
        public_base_url="https://example.com",
        cors_origins="https://example.com",
        trusted_proxy_cidrs="172.16.0.0/12",
    )
    assert settings_value.secret_key == secret


def test_signed_webhook_envelope_has_timestamp_delivery_id_and_signed_body():
    body = b'{"event":"test"}'
    timestamp, delivery_id, signature = _signed_webhook_envelope(
        "whsec_test",
        "delivery-123",
        body,
        1700000000,
    )
    assert timestamp == "1700000000"
    assert delivery_id == "delivery-123"
    assert len(signature) == 64
    expected = hmac.new(
        b"whsec_test",
        b"1700000000.delivery-123.{\"event\":\"test\"}",
        hashlib.sha256,
    ).hexdigest()
    assert signature == expected
    modified = hmac.new(
        b"whsec_test",
        b"1700000000.delivery-123.{\"event\":\"modified\"}",
        hashlib.sha256,
    ).hexdigest()
    assert modified != signature
    retry_signature = _signed_webhook_envelope(
        "whsec_test",
        "delivery-123",
        body,
        1700000000,
    )[2]
    assert retry_signature == signature


def test_suspended_app_worker_never_posts_unsigned_delivery(monkeypatch):
    from types import SimpleNamespace
    from app.services import tasks

    installation = SimpleNamespace(
        id="installation-1",
        status="suspended",
        enabled=False,
        config={"webhook_url": "https://hooks.example.com/events"},
    )
    app = SimpleNamespace(id="app-1", slug="sandbox-app", status="suspended")
    seller = SimpleNamespace(id="seller-1")

    class FakeDB:
        def get(self, model, value):
            if model.__name__ == "AppInstallation":
                return installation
            if model.__name__ == "App":
                return app
            if model.__name__ == "Seller":
                return seller
            return None

        def add(self, _value):
            pass

        def commit(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(tasks, "SessionLocal", lambda: FakeDB())
    posted = []
    monkeypatch.setattr(tasks, "post_webhook", lambda *args, **kwargs: posted.append((args, kwargs)) or 200)
    tasks.deliver_app_webhook({
        "installation_id": "installation-1",
        "app_id": "app-1",
        "seller_id": "seller-1",
        "delivery_id": "delivery-1",
        "event": "order.created",
        "payload": {"order_id": "order-1"},
    })
    assert posted == []


def test_active_app_worker_never_posts_without_signing_secret(monkeypatch):
    from types import SimpleNamespace
    from app.services import tasks

    installation = SimpleNamespace(
        id="installation-2",
        status="active",
        enabled=True,
        config={"webhook_url": "https://hooks.example.com/events"},
    )
    app = SimpleNamespace(id="app-2", slug="sandbox-app", status="approved")
    seller = SimpleNamespace(id="seller-2")

    class FakeDB:
        def get(self, model, value):
            if model.__name__ == "AppInstallation":
                return installation
            if model.__name__ == "App":
                return app
            if model.__name__ == "Seller":
                return seller
            return None

        def add(self, _value):
            pass

        def commit(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(tasks, "SessionLocal", lambda: FakeDB())
    posted = []
    monkeypatch.setattr(tasks, "post_webhook", lambda *args, **kwargs: posted.append((args, kwargs)) or 200)
    tasks.deliver_app_webhook({
        "installation_id": "installation-2",
        "app_id": "app-2",
        "seller_id": "seller-2",
        "delivery_id": "delivery-2",
        "event": "order.created",
        "payload": {"order_id": "order-2"},
    })
    assert posted == []


def test_compose_and_deploy_configs_have_no_insecure_secret_fallback():
    root = Path(__file__).resolve().parents[2]
    compose = (root / "docker-compose.yml").read_text()
    deploy = (root / "deploy/docker-compose.prod.yml").read_text()
    assert "${secret_key:-" not in compose.lower()
    assert "${secret_key:?set secret_key" in compose.lower()
    assert "${secret_key:?set secret_key" in deploy.lower()
    assert 'ENVIRONMENT: development' in compose
    assert 'ENVIRONMENT: production' in deploy
    assert 'redis:' in deploy
    assert 'worker:' in deploy
    assert 'REDIS_URL: redis://redis:6379/0' in deploy
    assert '/ready' in deploy
    assert 'entrypoint:' in deploy
    assert 'python", "-m", "app.workers.runner' in deploy
    assert 'internal:' in deploy
    assert 'TRUSTED_PROXY_CIDRS' in deploy
    assert 'COOKIE_SECURE: "true"' in deploy
    assert 'REQUIRE_EXTERNAL_ORDER_SIGNATURE: "true"' in deploy


def _request(peer: str, forwarded: str = "") -> Request:
    headers = [(b"x-forwarded-for", forwarded.encode())] if forwarded else []
    return Request({
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": headers,
        "client": (peer, 12345),
        "server": ("testserver", 80),
        "scheme": "http",
        "http_version": "1.1",
    })


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/hook",
        "http://10.0.0.1/hook",
        "http://169.254.169.254/latest/meta-data",
        "http://[::1]/hook",
        "http://[::ffff:127.0.0.1]/hook",
        "http://localhost/hook",
        "http://service.local/hook",
        "https://user:password@example.com/hook",
        "https://example.com:8443/hook",
        "https://example.com/hook#fragment",
    ],
)
def test_webhook_url_syntax_rejects_unsafe_targets(url):
    with pytest.raises(ValueError):
        parse_webhook_url(url)
    with pytest.raises(ValueError):
        WebhookCreateIn(url=url, events=["order.created"])


def test_app_webhook_config_is_validated_on_create_and_update():
    with pytest.raises(ValueError):
        AppInstallIn(config={"webhook_url": "http://127.0.0.1/internal"})
    with pytest.raises(ValueError):
        AppInstallationUpdateIn(config={"webhook_url": "https://example.com:444/hook"})
    with pytest.raises(ValueError, match="webhook_secret"):
        AppInstallIn(config={"webhook_url": "https://hooks.example.com/events"})
    valid = AppInstallIn(config={
        "webhook_url": "https://hooks.example.com/events",
        "webhook_secret": "whsec_test_secret_16",
    })
    assert valid.config["webhook_url"] == "https://hooks.example.com/events"


def test_webhook_resolution_rejects_mixed_public_and_private_addresses(monkeypatch):
    def resolve(host, port, type):
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", port)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port)),
        ]

    monkeypatch.setattr(safe_webhooks.socket, "getaddrinfo", resolve)
    with pytest.raises(ValidationError, match="non-public address"):
        resolve_public_addresses("https://hooks.example.com/events")


def test_webhook_dns_is_pinned_to_the_validated_address(monkeypatch):
    def resolve(host, port, type):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", port))]

    monkeypatch.setattr(safe_webhooks.socket, "getaddrinfo", resolve)
    hostname, addresses = resolve_public_addresses("https://hooks.example.com/events")
    assert hostname == "hooks.example.com"
    assert addresses == ("8.8.8.8",)

    def capture_connection(_self, host, _port, _timeout=None, _local_address=None, _socket_options=None):
        return host

    monkeypatch.setattr(SyncBackend, "connect_tcp", capture_connection)
    backend = PinnedSyncBackend(hostname, addresses)
    assert backend.connect_tcp(hostname, 443) == "8.8.8.8"
    with pytest.raises(OSError, match="host changed"):
        backend.connect_tcp("other.example.com", 443)


def test_webhook_resolution_blocks_non_public_ipv4_mapped_ipv6():
    assert not safe_webhooks.is_public_ip(ip_address("::ffff:127.0.0.1"))


def test_rate_limit_ignores_forwarded_ip_from_untrusted_peer(monkeypatch):
    monkeypatch.setattr(settings, "trusted_proxy_cidrs", "10.0.0.0/8")
    assert client_key(_request("198.51.100.10", "203.0.113.99"), "auth") == "auth:198.51.100.10"


def test_rate_limit_uses_forwarded_chain_only_from_trusted_proxy(monkeypatch):
    monkeypatch.setattr(settings, "trusted_proxy_cidrs", "10.0.0.0/8")
    assert client_key(
        _request("10.0.0.3", "198.51.100.10, 10.0.0.2"),
        "auth",
    ) == "auth:198.51.100.10"


def test_rate_limit_rejects_when_shared_redis_limiter_is_down(monkeypatch):
    class UnavailableRedis:
        def eval(self, *_args):
            raise redis.exceptions.ConnectionError("offline")

    monkeypatch.setattr(settings, "rate_limit_enabled", True)
    monkeypatch.setattr(settings, "redis_url", "redis://limiter-test")
    monkeypatch.setattr("app.core.rate_limit._redis_client", lambda _url: UnavailableRedis())
    with pytest.raises(ServiceUnavailable):
        SlidingWindowLimiter().check("auth:client", 1, 60)


def test_rate_limit_enforces_shared_redis_window(monkeypatch):
    class LimitedRedis:
        def eval(self, *_args):
            return [0, 4]

    monkeypatch.setattr(settings, "rate_limit_enabled", True)
    monkeypatch.setattr(settings, "redis_url", "redis://limiter-test")
    monkeypatch.setattr("app.core.rate_limit._redis_client", lambda _url: LimitedRedis())
    with pytest.raises(RateLimited, match="4 seconds"):
        SlidingWindowLimiter().check("auth:client", 1, 60)
