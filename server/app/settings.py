"""Settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    relay_secret: str = ""
    site_url: str = "http://localhost:3000"
    allowed_hosts: tuple[str, ...] = ("localhost:*", "127.0.0.1:*")
    requests_per_minute: int = 60
    max_body_bytes: int = 16_384


def load_settings() -> Settings:
    secret = os.environ.get("RELAY_SECRET", "")
    if os.environ.get("APP_ENV") == "production" and len(secret) < 32:
        raise RuntimeError("RELAY_SECRET must be at least 32 characters in production.")
    hosts = os.environ.get("ALLOWED_HOSTS", "localhost:*,127.0.0.1:*").split(",")
    return Settings(
        relay_secret=secret,
        site_url=os.environ.get("SITE_URL", "http://localhost:3000").rstrip("/"),
        allowed_hosts=tuple(host.strip() for host in hosts if host.strip()),
    )
