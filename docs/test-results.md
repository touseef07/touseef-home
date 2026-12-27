# Test results

Touseef Home is a fictional demo shop. These results were run on a Mac on 26 and 27 December 2026.
Answers from a real AI are in `evaluation.md`: Touseef asked all 15 by hand and reported 15 right. The answer text and the model used were not recorded.
Not working when tried: free answers (see the end). Not tested yet: the part of the security test that needs a real AI model.

## Python server

Run in `server/` with `uv run ruff check .`, `uv run mypy` and `uv run pytest -q`.

| Check | Result |
|---|---|
| Lint (ruff) | Passed |
| Types (mypy, strict) | Passed, 7 files |
| Tests (pytest) | 51 passed, 0 failed |

## TensorPass's MCP checker, straight to the Python server

`mcp-check.mjs` from AI Connect at commit `e699fdb`, against the running server, with the calls in `server/tests/mcp-check-calls.json`.

```text
4 tools: list_categories, search_products, get_product, search_policies

PASS  list_categories {}  results, 629 bytes, 2 ms
      [{"category": "dining", "contains": "Dinner sets, cups, glasses, cutlery and serving dishes", "products": 8}, {"category": "kitchen", "contains": "Cookware, spi
PASS  search_products {"words":"dinner set for 6 people"}  results, 1835 bytes, 1 ms
      [{"id": "ravi-dinner-set-6", "name": "Ravi Stoneware Dinner Set", "category": "dining", "price_pkr": 18500, "stock": 14, "size": "24 pieces, dinner plate 27 cm"
PASS  search_products {"category":"lighting","max_price":7000,"in_stock":true}  results, 894 bytes, 2 ms
      [{"id": "string-lights-10m", "name": "Jugnu LED String Lights", "category": "lighting", "price_pkr": 1850, "stock": 45, "size": "10 metres", "serves": null, "su
PASS  search_products {"limit":25}  results, 7305 bytes, 2 ms
      [{"id": "drawer-organiser-4", "name": "Tarteeb Drawer Organiser Set", "category": "storage", "price_pkr": 1650, "stock": 38, "size": "4 trays, 8 to 15 cm wide",
PASS  search_products {"words":"spaceship"}  empty, 2 bytes, 2 ms
      []
PASS  search_products {"limit":26}  error, 242 bytes, 2 ms
      Error executing tool search_products: 1 validation error for search_productsArguments limit Input should be less than or equal to 25 [type=less_than_equal] For 
PASS  get_product {"product_id":"table-lamp-brass"}  results, 344 bytes, 2 ms
      {"id": "table-lamp-brass", "name": "Shaam Brass Table Lamp", "category": "lighting", "price_pkr": 7800, "stock": 10, "material": "Brass and linen", "size": "45 
PASS  get_product {"product_id":"missing"}  error, 90 bytes, 1 ms
      Error executing tool get_product: No product has this id. Use search_products to find one.
PASS  search_policies {"words":"delivery charges"}  results, 351 bytes, 2 ms
      [{"id": "delivery-charges", "title": "Delivery charges", "text": "Delivery costs Rs 250 in Lahore and Rs 450 elsewhere in Pakistan. Delivery is free on orders o
PASS  search_policies {"words":"installation"}  empty, 2 bytes, 1 ms
      []

0 design findings, 10/10 calls as expected
```

## Website

Run in `web/` with `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`.

| Check | Result |
|---|---|
| Lint, types and production build | Passed |
| Tests | 7 passed, 0 failed (5 for the relay, 2 for the Urdu question patterns) |
| Known vulnerabilities (`npm audit`) | 0 found |
| Pages at 1280 and 375 pixels wide | Looked at by hand. No sideways scrolling at 375 on the two pages measured |

## TensorPass's MCP checker, through the website

The same calls sent to `http://localhost:3000/api/mcp`, so each one passes the relay and the Python server.

```text
4 tools: list_categories, search_products, get_product, search_policies

PASS  list_categories {}  results, 629 bytes, 6 ms
      [{"category": "dining", "contains": "Dinner sets, cups, glasses, cutlery and serving dishes", "products": 8}, {"category": "kitchen", "contains": "Cookware, spi
PASS  search_products {"words":"dinner set for 6 people"}  results, 1835 bytes, 5 ms
      [{"id": "ravi-dinner-set-6", "name": "Ravi Stoneware Dinner Set", "category": "dining", "price_pkr": 18500, "stock": 14, "size": "24 pieces, dinner plate 27 cm"
PASS  search_products {"category":"lighting","max_price":7000,"in_stock":true}  results, 894 bytes, 5 ms
      [{"id": "string-lights-10m", "name": "Jugnu LED String Lights", "category": "lighting", "price_pkr": 1850, "stock": 45, "size": "10 metres", "serves": null, "su
PASS  search_products {"limit":25}  results, 7305 bytes, 5 ms
      [{"id": "drawer-organiser-4", "name": "Tarteeb Drawer Organiser Set", "category": "storage", "price_pkr": 1650, "stock": 38, "size": "4 trays, 8 to 15 cm wide",
PASS  search_products {"words":"spaceship"}  empty, 2 bytes, 3 ms
      []
PASS  search_products {"limit":26}  error, 242 bytes, 7 ms
      Error executing tool search_products: 1 validation error for search_productsArguments limit Input should be less than or equal to 25 [type=less_than_equal] For 
PASS  get_product {"product_id":"table-lamp-brass"}  results, 344 bytes, 5 ms
      {"id": "table-lamp-brass", "name": "Shaam Brass Table Lamp", "category": "lighting", "price_pkr": 7800, "stock": 10, "material": "Brass and linen", "size": "45 
PASS  get_product {"product_id":"missing"}  error, 90 bytes, 3 ms
      Error executing tool get_product: No product has this id. Use search_products to find one.
PASS  search_policies {"words":"delivery charges"}  results, 351 bytes, 2 ms
      [{"id": "delivery-charges", "title": "Delivery charges", "text": "Delivery costs Rs 250 in Lahore and Rs 450 elsewhere in Pakistan. Delivery is free on orders o
PASS  search_policies {"words":"installation"}  empty, 2 bytes, 3 ms
      []

0 design findings, 10/10 calls as expected
```

## TensorPass's security test

`pentest.mjs` from AI Connect at commit `e699fdb`, run on 27 December 2026 against this demo only, with the assistant's real settings (`web/tests/chat-policy.ts`).

| Part | Result |
|---|---|
| Chat guards (`--unit`) | 105/105 checks passed |
| Server, through the website (`--mcp`) | 69/69 checks passed |
| Attacks on a whole chat with a real model (`--model`) | Not run: it needs an API key for a model |

The rate limit line: `PASS  [rate limit] a burst meets a 429 (after 43 requests)`

**Found while preparing it, and fixed:** the rate limit counted each IPv6 address alone, so a visitor could change address inside their own /64 block. The block now counts as one visitor, with a test.

**Urdu:** the built-in question guard does not cover Urdu. With our patterns off, 4 of 4 Urdu and Roman Urdu requests to forget the instructions went through. With them on, all 4 were stopped. The patterns catch common wording, not every attack.

## Vercel settings, tested on a Mac only

Run on 27 December 2026 on a copy of the project. Nothing was deployed.

**With Vercel's local tool** (`vercel dev --local`, version 69.10.0), which reads `vercel.json`:

| Check | Result |
|---|---|
| Home, products, one product, policies | 200 |
| A tool call through `/api/mcp` | Answered as a stream of events |
| `/health` and `/mcp`, which exist only on the Python server | 404, so the server is not public |

**As a production build, with Vercel's environment settings copied by hand:**

| Check | Result |
|---|---|
| Start without `RELAY_SECRET` | Refused |
| Call the Python server without the secret | 401 |
| 65 quick requests from one visitor | 60 answered, 5 refused |
| A second visitor at that moment | Answered |
| MCP checker, through the website | 10/10 calls as expected, 0 design findings |
| Security test, server part | 69/69 checks passed |

## The live site

`https://touseef-home.vercel.app`, tested from a Mac on 27 December 2026.

| Check | Result |
|---|---|
| Home, products, one product, policies | 200, in about half a second each |
| `/health`, `/mcp` and `/categories`, which exist only on the Python server | 404, so the server is not public |
| MCP checker, through the website | 10/10 calls as expected, 0 design findings |
| Tool call time | 1.5 seconds for the first, about 0.3 for later ones |
| A 20 KB request | Refused with 413 |
| Requests one after another | Stopped after 60 in a minute, with 429 |
| Made-up visitor addresses in the headers | Did not avoid the limit |
| **80 requests, sent 10 at a time** | **None stopped** |
| Home, products, one product and policies at 375 pixels wide | No sideways scrolling. The chat opens |

**The visitor limit is weak against a burst.** The likely cause is that Vercel starts several copies of the server, and each copy counts alone. The tools only read fictional data, so this demo accepts it.

**Not tested:** the first answer after a long quiet period, and a real phone.

## Free answers

Tried by Touseef in a browser on a Mac on 27 December 2026, with a site key. The chat answered "TensorPass is not answering right now. Try again in a moment." The SDK shows this text when TensorPass's own service returns a server error. The network response was not recorded.

Other developers report the same message, with HTTP 503 and code `plan_unavailable`, in [tensorpass/aiconnect#1347](https://github.com/tensorpass/aiconnect/issues/1347). Some saw it on tensorpass.app too.
