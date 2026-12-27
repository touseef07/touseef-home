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


def is_hosted() -> bool:
    """Vercel sets VERCEL_ENV itself. Any other host needs APP_ENV=production."""
    return os.environ.get("APP_ENV") == "production" or os.environ.get("VERCEL_ENV") in (
        "production",
        "preview",
    )


def site_url() -> str:
    """The website's address: SITE_URL, or else the main domain that Vercel reports."""
    if chosen := os.environ.get("SITE_URL"):
        return chosen.rstrip("/")
    if domain := os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"):
        return f"https://{domain}"
    return "http://localhost:3000"


def load_settings() -> Settings:
    secret = os.environ.get("RELAY_SECRET", "")
    if is_hosted() and len(secret) < 32:
        raise RuntimeError("RELAY_SECRET must be at least 32 characters when hosted.")
    hosts = os.environ.get("ALLOWED_HOSTS", "localhost:*,127.0.0.1:*").split(",")
    return Settings(
        relay_secret=secret,
        site_url=site_url(),
        allowed_hosts=tuple(host.strip() for host in hosts if host.strip()),
    )
