import json
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings

SECRET = "test-only-relay-secret-0123456789abcdef"


class McpClient:
    """Speaks to /mcp the way the browser does, through the whole server."""

    def __init__(self, http: TestClient, headers: dict[str, str] | None = None) -> None:
        self.http = http
        self.headers = {"Accept": "application/json, text/event-stream", **(headers or {})}

    def post(self, method: str, params: dict[str, Any] | None = None, **headers: str) -> Any:
        body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
        return self.http.post("/mcp", json=body, headers={**self.headers, **headers})

    def result(self, method: str, params: dict[str, Any] | None = None) -> Any:
        response = self.post(method, params)
        assert response.status_code == 200, response.text
        assert response.headers["content-type"].startswith("text/event-stream")
        data = [line[5:] for line in response.text.splitlines() if line.startswith("data:")]
        return json.loads(data[-1])["result"]

    def call(self, tool: str, **arguments: Any) -> tuple[bool, str]:
        """Whether the tool failed, and its text."""
        result = self.result("tools/call", {"name": tool, "arguments": arguments})
        return result.get("isError", False), result["content"][0]["text"]

    def data(self, tool: str, **arguments: Any) -> Any:
        failed, text = self.call(tool, **arguments)
        assert not failed, text
        return json.loads(text)


@pytest.fixture
def http() -> Iterator[TestClient]:
    app = create_app(Settings(requests_per_minute=1000))
    with TestClient(app, base_url="http://localhost:8000") as client:
        yield client


@pytest.fixture
def mcp(http: TestClient) -> McpClient:
    return McpClient(http)


@pytest.fixture
def relayed() -> Iterator[TestClient]:
    """A server set up as in production: with a secret, and 5 requests a minute."""
    app = create_app(Settings(relay_secret=SECRET, requests_per_minute=5))
    with TestClient(app, base_url="http://localhost:8000") as client:
        yield client
