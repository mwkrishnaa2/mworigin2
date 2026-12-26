from functools import lru_cache
import ipaddress
import math

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Mworigin"
    environment: str = "development"
    debug: bool = True
    api_prefix: str = "/api/v1"

    secret_key: str = "dev-only-change-me-in-production-please"
    access_token_minutes: int = 60 * 24 * 7
    cookie_name: str = "mw_access"
    csrf_cookie_name: str = "mw_csrf"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    database_url: str = "sqlite:///./minuteway.db"
    redis_url: str = ""

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    upload_dir: str = "./uploads"
    max_upload_bytes: int = 5 * 1024 * 1024
    public_base_url: str = "http://localhost:8000"
    creator_frontend_url: str = "http://localhost:5173"
    creator_media_dir: str = "./creator_media"
    creator_media_max_bytes: int = 100 * 1024 * 1024
    creator_media_bucket: str = ""
    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_redirect_uri: str = ""
    meta_graph_version: str = ""
    meta_oauth_scopes: str = "instagram_business_basic,instagram_business_manage_insights,instagram_business_manage_messages"
    meta_token_kms_key_id: str = ""
    meta_webhook_verify_token: str = ""

    s3_bucket: str = ""
    s3_endpoint: str = ""
    s3_region: str = "ap-south-1"
    s3_access_key: str = ""
    s3_secret_key: str = ""

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "no-reply@minuteway.local"

    rate_limit_enabled: bool = True
    rate_limit_auth_per_minute: int = 10
    rate_limit_enquiry_per_hour: int = 20
    trusted_proxy_cidrs: str = ""
    test_store_log_requests_per_minute: int = 30
    require_external_order_signature: bool = False
    external_order_event_max_age_seconds: int = 300
    queue_max_attempts: int = 5
    seed_on_startup: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.environment.lower() == "production":
            weak_keys = {
                "dev-only-change-me-in-production-please",
                "change-me-in-production-please-use-a-long-random-secret",
            }
            secret = self.secret_key.strip()
            if len(secret) < 32 or secret in weak_keys:
                raise ValueError("SECRET_KEY must be a unique random value of at least 32 characters in production")
            counts = {char: secret.count(char) for char in set(secret)}
            entropy = -sum((count / len(secret)) * math.log2(count / len(secret)) for count in counts.values())
            if len(counts) < 12 or entropy < 3.5:
                raise ValueError("SECRET_KEY has insufficient entropy in production")
            if not self.redis_url:
                raise ValueError("REDIS_URL is required in production")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true in production")
            if not self.require_external_order_signature:
                raise ValueError("REQUIRE_EXTERNAL_ORDER_SIGNATURE must be true in production")
            if self.database_url.startswith("sqlite"):
                raise ValueError("SQLite is not supported for the production runtime")
            if not self.public_base_url.startswith("https://"):
                raise ValueError("PUBLIC_BASE_URL must use HTTPS in production")
            if "*" in self.cors_origins:
                raise ValueError("Wildcard CORS origins are not allowed in production")
            if not self.trusted_proxy_cidrs.strip():
                raise ValueError("TRUSTED_PROXY_CIDRS must be configured in production")
        return self

    @field_validator("trusted_proxy_cidrs")
    @classmethod
    def valid_trusted_proxy_cidrs(cls, value: str) -> str:
        try:
            for item in value.split(","):
                if item.strip():
                    ipaddress.ip_network(item.strip(), strict=False)
        except ValueError as exc:
            raise ValueError("TRUSTED_PROXY_CIDRS must contain valid IP networks") from exc
        return value

    @property
    def trusted_proxy_networks(self) -> tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...]:
        return tuple(
            ipaddress.ip_network(item.strip(), strict=False)
            for item in self.trusted_proxy_cidrs.split(",")
            if item.strip()
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
