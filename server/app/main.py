"""The web server: the MCP endpoint for AI, and plain JSON for the website's own pages."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from mcp.server.transport_security import TransportSecuritySettings

from app.database import Row, ShopDatabase
from app.limits import Gatekeeper
from app.mcp_server import Category, create_mcp_server
from app.settings import Settings, load_settings


def create_app(settings: Settings) -> FastAPI:
    database = ShopDatabase()
    mcp_server = create_mcp_server(database, settings.site_url)
    # The host check protects a server that has no secret, as on your own computer. With a secret,
    # only the relay gets this far, and a hosted server's internal name is not known ahead.
    transport_security = TransportSecuritySettings(
        validate_host=not settings.relay_secret,
        allowed_hosts=list(settings.allowed_hosts),
        allowed_origins=[settings.site_url],
    )
    # Stateless: each request stands alone. json_response stays off, so answers stream as events.
    mcp_app = mcp_server.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=True,
        max_request_body_size=settings.max_body_bytes,
        transport_security=transport_security,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        async with mcp_server.session_manager.run():
            yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/categories")
    def categories() -> list[Row]:
        return database.categories()

    @app.get("/products")
    def products(category: Category | None = None) -> list[Row]:
        return database.search_products(category=category, limit=100)

    @app.get("/products/{product_id}")
    def product(product_id: str) -> Row:
        found = database.get_product(product_id)
        if found is None:
            raise HTTPException(404, "No such product.")
        return found

    @app.get("/policies")
    def policies() -> list[Row]:
        return database.all_policies()

    app.mount("/", mcp_app)
    app.add_middleware(
        Gatekeeper,
        relay_secret=settings.relay_secret,
        requests_per_minute=settings.requests_per_minute,
    )
    return app


app = create_app(load_settings())
