"""Decides who may call the server, and how often.

In production only the website's relay knows the secret. The relay also says which visitor a
request came from. That address is believed only together with the right secret, so nobody can
invent addresses to avoid the limit.
"""

import hmac
import ipaddress
import time
from collections import OrderedDict, deque

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

SECRET_HEADER = "x-relay-secret"  # noqa: S105 - the header's name, not a secret
VISITOR_HEADER = "x-visitor-address"
WINDOW_SECONDS = 60.0
MAX_VISITORS = 10_000


def visitor_key(address: str) -> str:
    """What the limit counts. An IPv6 visitor owns a whole /64 block of addresses, so it is one."""
    try:
        ip = ipaddress.ip_address(address.strip())
    except ValueError:
        return address[:64]
    if isinstance(ip, ipaddress.IPv4Address):
        return str(ip)
    if ip.ipv4_mapped:
        return str(ip.ipv4_mapped)
    return str(ipaddress.ip_network((ip, 64), strict=False))


class RateLimiter:
    """Allows each visitor a number of requests in any 60 seconds. Kept in this process only."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._visitors: OrderedDict[str, deque[float]] = OrderedDict()

    def seconds_to_wait(self, visitor: str, now: float) -> int:
        """0 when the request may go ahead, otherwise how long to wait."""
        times = self._visitors.setdefault(visitor, deque())
        self._visitors.move_to_end(visitor)
        while times and now - times[0] >= WINDOW_SECONDS:
            times.popleft()
        if len(times) >= self._limit:
            return max(1, int(WINDOW_SECONDS - (now - times[0])) + 1)
        times.append(now)
        while len(self._visitors) > MAX_VISITORS:
            self._visitors.popitem(last=False)
        return 0


class Gatekeeper:
    """Runs before every request. A plain ASGI class, so streamed answers are never held back."""

    def __init__(self, app: ASGIApp, relay_secret: str, requests_per_minute: int) -> None:
        self._app = app
        self._secret = relay_secret.encode()
        self._limiter = RateLimiter(requests_per_minute)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        refusal = self._refusal(Request(scope)) if scope["type"] == "http" else None
        await (refusal or self._app)(scope, receive, send)

    def _refusal(self, request: Request) -> JSONResponse | None:
        if request.url.path == "/health":
            return None
        visitor = request.client.host if request.client else "unknown"
        if self._secret:
            given = request.headers.get(SECRET_HEADER, "").encode()
            if not hmac.compare_digest(given, self._secret):
                return JSONResponse({"error": "Not allowed."}, 401)
            visitor = request.headers.get(VISITOR_HEADER, visitor)
        if request.url.path.rstrip("/") != "/mcp":
            return None
        if request.method != "POST":
            return JSONResponse({"error": "Use POST."}, 405, {"Allow": "POST"})
        wait = self._limiter.seconds_to_wait(visitor_key(visitor), time.monotonic())
        if wait:
            return JSONResponse(
                {"error": "Too many requests. Please wait a moment."},
                429,
                {"Retry-After": str(wait)},
            )
        return None
