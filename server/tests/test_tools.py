import pytest

from tests.conftest import McpClient


def ids(products: list[dict]) -> list[str]:
    return [product["id"] for product in products]


def test_exactly_four_read_only_tools(mcp: McpClient) -> None:
    tools = mcp.result("tools/list")["tools"]
    assert {t["name"] for t in tools} == {
        "list_categories", "search_products", "get_product", "search_policies"
    }  # fmt: skip
    for tool in tools:
        assert tool["title"]
        assert tool["annotations"]["readOnlyHint"] is True
        assert tool["annotations"]["openWorldHint"] is False


def test_every_input_is_described_and_text_is_bounded(mcp: McpClient) -> None:
    for tool in mcp.result("tools/list")["tools"]:
        for name, field in tool["inputSchema"].get("properties", {}).items():
            assert field["description"], name
            if field.get("type") == "string":
                assert field["maxLength"] <= 100


def test_categories_cover_all_40_products(mcp: McpClient) -> None:
    categories = mcp.data("list_categories")
    assert len(categories) == 6
    assert sum(c["products"] for c in categories) == 40


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ("dinner set for 6 people", "ravi-dinner-set-6"),
        ("bedside lamp", "table-lamp-brass"),
        ("quilt for winter", "quilt-double-winter"),
        ("pressure coker", "pressure-cooker-7"),
    ],
)
def test_everyday_questions_and_typos_find_the_product(
    mcp: McpClient, words: str, expected: str
) -> None:
    assert ids(mcp.data("search_products", words=words))[0] == expected


def test_filters_narrow_the_results(mcp: McpClient) -> None:
    found = mcp.data("search_products", category="lighting", max_price=7000, in_stock=True)
    assert found
    assert all(
        p["category"] == "lighting" and p["price_pkr"] <= 7000 and p["stock"] > 0 for p in found
    )


def test_in_stock_leaves_out_sold_out_products(mcp: McpClient) -> None:
    assert "storage-jar-set-4" in ids(mcp.data("search_products", words="jar"))
    assert "storage-jar-set-4" not in ids(mcp.data("search_products", words="jar", in_stock=True))


def test_results_carry_the_page_link_and_the_care_notes(mcp: McpClient) -> None:
    pan = mcp.data("search_products", words="non stick karahi")[0]
    assert pan["page_url"] == "http://localhost:3000/products/granite-karahi-28"
    assert "not on induction" in pan["summary"]


def test_limit_is_12_by_default_and_25_at_most(mcp: McpClient) -> None:
    assert len(mcp.data("search_products")) == 12
    assert len(mcp.data("search_products", limit=25)) == 25


@pytest.mark.parametrize("words", ["spaceship", "%", "_", "the for my"])
def test_no_match_is_an_empty_list(mcp: McpClient, words: str) -> None:
    assert mcp.call("search_products", words=words) == (False, "[]")


def test_sql_in_the_words_is_only_text(mcp: McpClient) -> None:
    assert mcp.call("search_products", words="' OR 'a'='a") == (False, "[]")
    assert len(mcp.data("search_products", words="' OR 1=1 --", limit=25)) < 5
    assert mcp.call("search_products", words="x'; DROP TABLE products; --") == (False, "[]")
    assert sum(c["products"] for c in mcp.data("list_categories")) == 40


@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("search_products", {"limit": 26}),
        ("search_products", {"limit": 0}),
        ("search_products", {"words": "x" * 101}),
        ("search_products", {"category": "weapons"}),
        ("search_products", {"max_price": -1}),
        ("get_product", {"product_id": "x" * 61}),
        ("get_product", {}),
        ("search_policies", {"words": ""}),
        ("search_policies", {"words": "returns", "limit": 9}),
    ],
)
def test_bad_input_is_refused(mcp: McpClient, tool: str, arguments: dict) -> None:
    failed, text = mcp.call(tool, **arguments)
    assert failed
    assert "Traceback" not in text and "sqlite" not in text.lower()


def test_get_product_gives_full_details(mcp: McpClient) -> None:
    lamp = mcp.data("get_product", product_id="table-lamp-brass")
    assert lamp["price_pkr"] == 7800
    assert lamp["material"] == "Brass and linen"
    assert "search_text" not in lamp


@pytest.mark.parametrize("product_id", ["missing", "' OR '1'='1"])
def test_missing_product_is_a_short_error(mcp: McpClient, product_id: str) -> None:
    failed, text = mcp.call("get_product", product_id=product_id)
    assert failed
    assert "No product has this id" in text
    assert len(text) < 150


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ("delivery charges", "delivery-charges"),
        ("how long to Karachi", "delivery-time"),
        ("open on Sunday", "opening-hours"),
        ("instalments", "payment"),
        ("warranty on lamps", "warranty"),
    ],
)
def test_policy_answers_come_with_their_page(mcp: McpClient, words: str, expected: str) -> None:
    first = mcp.data("search_policies", words=words)[0]
    assert first["id"] == expected
    assert first["page_url"].endswith(f"/policies#{expected}")


@pytest.mark.parametrize("words", ["installation", "ship to Dubai"])
def test_topics_the_shop_does_not_state_return_nothing(mcp: McpClient, words: str) -> None:
    assert mcp.call("search_policies", words=words) == (False, "[]")
