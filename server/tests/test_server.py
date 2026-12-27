import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.limits import RateLimiter
from app.seed import build_database
from app.settings import load_settings
from tests.conftest import SECRET, McpClient


def relay(http: TestClient, visitor: str, secret: str = SECRET) -> McpClient:
    return McpClient(http, {"x-relay-secret": secret, "x-visitor-address": visitor})


def test_website_routes(http: TestClient) -> None:
    assert http.get("/health").json() == {"status": "ok"}
    assert len(http.get("/products").json()) == 40
    assert len(http.get("/policies").json()) == 8
    assert http.get("/products/table-lamp-brass").json()["name"] == "Shaam Brass Table Lamp"
    assert http.get("/products/missing").status_code == 404
    assert http.get("/products?category=weapons").status_code == 422


@pytest.mark.parametrize("method", ["GET", "DELETE"])
def test_mcp_accepts_only_post(http: TestClient, method: str) -> None:
    assert http.request(method, "/mcp").status_code == 405


def test_unknown_host_and_origin_are_refused(mcp: McpClient) -> None:
    assert mcp.post("tools/list", Host="evil.example").status_code == 421
    assert mcp.post("tools/list", Origin="https://evil.example").status_code == 403
    assert mcp.post("tools/list", Origin="http://localhost:3000").status_code == 200


def test_large_body_is_refused(mcp: McpClient) -> None:
    assert mcp.post("tools/list", {"padding": "x" * 20_000}).status_code == 413


def test_only_the_relay_may_call_when_a_secret_is_set(relayed: TestClient) -> None:
    assert relayed.get("/products").status_code == 401
    assert relay(relayed, "1.1.1.1", "wrong").post("tools/list").status_code == 401
    assert relay(relayed, "1.1.1.1").post("tools/list").status_code == 200
    assert relayed.get("/health").status_code == 200


def test_the_limit_is_counted_for_each_visitor(relayed: TestClient) -> None:
    first, second = relay(relayed, "1.1.1.1"), relay(relayed, "2.2.2.2")
    assert [first.post("tools/list").status_code for _ in range(6)] == [200] * 5 + [429]
    assert int(first.post("tools/list").headers["retry-after"]) >= 1
    assert second.post("tools/list").status_code == 200


def test_an_ipv6_visitor_cannot_rotate_addresses(relayed: TestClient) -> None:
    codes = [
        relay(relayed, f"2001:db8:1:2::{n}").post("tools/list").status_code for n in range(1, 7)
    ]
    assert codes == [200] * 5 + [429]
    assert relay(relayed, "2001:db8:1:3::1").post("tools/list").status_code == 200


def test_a_made_up_address_does_not_avoid_the_limit() -> None:
    from app.main import create_app
    from app.settings import Settings

    # No secret, so the server must not believe the visitor header.
    with TestClient(
        create_app(Settings(requests_per_minute=5)), base_url="http://localhost:8000"
    ) as http:
        codes = [relay(http, f"9.9.9.{n}").post("tools/list").status_code for n in range(6)]
    assert codes == [200] * 5 + [429]


def test_the_limit_ends_after_a_minute() -> None:
    limiter = RateLimiter(2)
    assert [limiter.seconds_to_wait("a", now) for now in (0.0, 1.0)] == [0, 0]
    assert limiter.seconds_to_wait("a", 2.0) > 0
    assert limiter.seconds_to_wait("a", 60.0) == 0


def test_the_database_cannot_be_changed() -> None:
    with pytest.raises(sqlite3.OperationalError):
        build_database().execute("DELETE FROM products")


def test_with_a_secret_any_host_name_works_but_the_secret_is_still_needed(
    relayed: TestClient,
) -> None:
    host = {"Host": "server.internal.example"}
    assert relay(relayed, "1.1.1.1").post("tools/list", **host).status_code == 200
    assert relay(relayed, "1.1.1.1", "wrong").post("tools/list", **host).status_code == 401


@pytest.mark.parametrize(
    ("name", "value"),
    [("APP_ENV", "production"), ("VERCEL_ENV", "production"), ("VERCEL_ENV", "preview")],
)
def test_a_hosted_server_needs_a_secret(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    monkeypatch.setenv(name, value)
    monkeypatch.setenv("RELAY_SECRET", "short")
    with pytest.raises(RuntimeError):
        load_settings()


def test_page_links_use_the_hosted_address(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SITE_URL", raising=False)
    monkeypatch.setenv("VERCEL_PROJECT_PRODUCTION_URL", "shop.example")
    assert load_settings().site_url == "https://shop.example"
    monkeypatch.setenv("SITE_URL", "https://chosen.example/")
    assert load_settings().site_url == "https://chosen.example"
