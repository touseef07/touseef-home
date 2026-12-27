"""The four read-only tools a visitor's AI can call."""

import json
from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from app.database import Row, ShopDatabase

Category = Literal["dining", "kitchen", "bedding", "lighting", "decor", "storage"]

# Details that get_product gives and a search leaves out, to keep results short.
LEFT_OUT = ("material", "colour")


def read_only(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, read_only_hint=True, open_world_hint=False)


def as_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def create_mcp_server(database: ShopDatabase, site_url: str) -> MCPServer:
    server = MCPServer("touseef-home", title="Touseef Home demo shop", version="0.1.0")

    def with_link(product: Row) -> Row:
        return {**product, "page_url": f"{site_url}/products/{product['id']}"}

    @server.tool(
        title="List categories",
        description="List the product categories of the shop, what each one contains and how many "
        "products it has. Call it once before the first search to learn the accepted categories.",
        annotations=read_only("List categories"),
        structured_output=False,
    )
    def list_categories() -> str:
        return as_json(database.categories())

    @server.tool(
        title="Search products",
        description="Search the shop's homeware. Every filter narrows the results, so send only "
        "the ones the visitor asked for. Returns id, name, price in Pakistani rupees, stock, a "
        "summary to check against the request, and page_url, best match first. Returns [] when "
        "nothing matches: then use fewer words or drop one filter.",
        annotations=read_only("Search products"),
        structured_output=False,
    )
    def search_products(
        words: Annotated[
            str,
            Field(
                max_length=100,
                description="What the visitor wants in a few English words, such as 'dinner set "
                "6' or 'bedside lamp'. Translate Urdu first. Leave empty to browse.",
            ),
        ] = "",
        category: Annotated[
            Category | None,
            Field(description="One category from list_categories. Leave out to search them all."),
        ] = None,
        max_price: Annotated[
            int | None,
            Field(
                ge=1,
                le=1_000_000,
                description="Highest price in Pakistani rupees. Leave out without a budget.",
            ),
        ] = None,
        in_stock: Annotated[
            bool, Field(description="True to leave out products that are sold out.")
        ] = False,
        limit: Annotated[
            int, Field(ge=1, le=25, description="How many products to return, 12 by default.")
        ] = 12,
    ) -> str:
        found = database.search_products(words, category, max_price, in_stock, limit)
        return as_json(
            [{k: v for k, v in with_link(p).items() if k not in LEFT_OUT} for p in found]
        )

    @server.tool(
        title="Get product",
        description="Get one product by its id: price in Pakistani rupees, stock, material, size, "
        "colour, care notes and page_url. Use an id that search_products returned.",
        annotations=read_only("Get product"),
        structured_output=False,
    )
    def get_product(
        product_id: Annotated[
            str,
            Field(
                min_length=1,
                max_length=60,
                description="The id field of a search result, such as 'table-lamp-brass'.",
            ),
        ],
    ) -> str:
        product = database.get_product(product_id)
        if product is None:
            raise ToolError("No product has this id. Use search_products to find one.")
        return as_json(with_link(product))

    @server.tool(
        title="Search shop policies",
        description="Find the shop's own rules on delivery time and charges, returns, damaged "
        "items, warranty, payment, opening hours and order changes. Returns the full text with "
        "its page_url. Returns [] when the shop has no rule on it: then say the shop does not "
        "state it, and do not guess.",
        annotations=read_only("Search shop policies"),
        structured_output=False,
    )
    def search_policies(
        words: Annotated[
            str,
            Field(
                min_length=1,
                max_length=100,
                description="The topic in one to three English words, such as 'delivery charges'.",
            ),
        ],
        limit: Annotated[
            int, Field(ge=1, le=8, description="How many sections to return, 3 by default.")
        ] = 3,
    ) -> str:
        found = database.search_policies(words, limit)
        return as_json([{**p, "page_url": f"{site_url}/policies#{p['id']}"} for p in found])

    return server
