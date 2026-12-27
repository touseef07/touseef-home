# Touseef Home

A demo homeware shop with an AI shopping assistant. Visitors ask in English, Urdu or Roman Urdu, and the assistant answers from the shop's own catalogue and policies.

**The shop is fictional.** Its products, prices and policies are made up, and nothing is for sale.

**Live demo:** [touseef-home.vercel.app](https://touseef-home.vercel.app)

![The home page of Touseef Home, with a demo notice at the top](docs/images/home.png)

## The problem it solves

Many shoppers describe a need, not a product name: "a dinner set for 6 people under Rs 20,000". Ordinary keyword search often fails on that, and delivery or return rules sit on separate pages.

For a shop owner, the assistant:

- finds suitable products from a plain question, with the price, stock and a link
- answers delivery, returns, warranty and payment questions from the shop's written policies
- is told to say when the shop does not state something, instead of guessing

## How it works

```text
Browser: Next.js page + AiChatPopup (TensorPass AI Connect)
   |  the chat runs on the visitor's own AI account
   |  tool calls go to /api/mcp on the same site
   v
Next.js relay: size limit, header allow list, streams the answer
   v
FastAPI + Python MCP server: secret check, rate limit
   v
SQLite in memory: 40 products, 8 policy sections
```

The assistant has four tools. All are read-only.

| Tool | What it does |
|---|---|
| `list_categories` | Lists the categories the catalogue accepts |
| `search_products` | Searches by words, category, maximum price and stock |
| `get_product` | Returns one product by its id |
| `search_policies` | Finds policy text, with a link to its page |

## Main choices

| Choice | Why | Trade-off |
|---|---|---|
| Relay on the site's own address | The browser needs no CORS setup and never sees the Python server's address or secret | One more step for each tool call |
| Shared secret between the relay and the server | The server trusts a visitor's address only from the relay, so a faked address does not avoid the rate limit | One secret to manage |
| SQLite in memory | The data is small and never changes, so there is no database to run | A real shop would need its live data |
| Read-only tools | A wrong or tricked answer cannot change an order or a price | The assistant cannot place orders |
| Our own Urdu patterns | The built-in question guard does not cover Urdu | They catch common wording, not every attack |

## Run it

You need [Node.js](https://nodejs.org) 22.18 or later and [uv](https://docs.astral.sh/uv/). uv downloads Python 3.13 if you do not have it. No env file is needed on your own computer.

**1. Start the Python server** in one terminal, from the project folder:

```bash
cd server
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**2. Start the website** in a second terminal, from the project folder:

```bash
cd web
npm ci
npm run build
npm start
```

**3. Open http://localhost:3000**, click the round button at the bottom right, and connect an AI account through AI Wallet or OpenRouter.

The pages work without an AI account. The chat needs one, because free answers require a TensorPass site key.

### Settings

`server/.env.example` and `web/.env.example` list every setting. Never commit a filled-in env file.

### Hosting on Vercel

`vercel.json` runs both parts in one Vercel project with [Vercel Services](https://vercel.com/docs/services), which is in beta. Only the website is public. It reaches the private Python server through an address that Vercel puts in `BACKEND_URL`.

| Setting in the Vercel project | Value |
|---|---|
| `RELAY_SECRET` | Required. At least 32 characters, from `openssl rand -hex 32`. Both parts read it |
| `NEXT_PUBLIC_TENSORPASS_SITE_KEY` | Optional. Turns on free answers. Add it before a build |

The server refuses to start without the secret. Page links use the project's main Vercel domain, unless `SITE_URL` is set.

On any other host, also set `APP_ENV=production`, `SITE_URL` and `BACKEND_URL`.

## Tests

```bash
cd server
uv run ruff check .
uv run mypy
uv run pytest -q
```

```bash
cd web
npm run lint
npm run typecheck
npm test
```

Results on 26 and 27 December 2026, on a Mac:

| Check | Result |
|---|---|
| Python server tests | 51 of 51 passed |
| Website tests | 7 of 7 passed |
| TensorPass's MCP checker, on the live site | 10 of 10 calls as expected, 0 design findings |
| TensorPass's security test, chat guards and server | 174 of 174 checks passed |
| TensorPass's security test, attacks on a real model | Not run |
| 15 questions asked by hand in the chat | 15 right, as reported by the tester. Answer text and model not recorded |
| 3 of them asked again on the live site, with ChatGPT | 2 right, 1 partly right. [Answers and screenshot](docs/evaluation.md) |

Details: [test results](docs/test-results.md) and [the 15 questions](docs/evaluation.md).

## Known limits

- Free answers are off on the live site, so visitors connect their own AI account. With a site key on a Mac, the one question tried on 27 December 2026 got "TensorPass is not answering right now". Others report the same in [tensorpass/aiconnect#1347](https://github.com/tensorpass/aiconnect/issues/1347).
- The rate limit of 60 requests a minute is counted in memory, so it is exact only while one copy of the server runs. On the live site, requests sent one after another stopped at 60, but none of 80 requests sent 10 at a time was stopped. A real shop would need one shared counter.
- The address of each visitor is read from Vercel's own header. On any other host, all visitors share one limit until the relay is changed.
- The assistant can still be wrong. Its answers depend on the AI account the visitor connects.
- The catalogue is a fixed file. There is no basket, payment or order.

## Who pays for the answers

| | The site's own API key | AI Connect |
|---|---|---|
| Who pays | The shop, for every answer | The visitor's own AI account, or TensorPass's free answers |
| Cost to the shop per answer | Grows with use | None |
| What the visitor needs | Nothing | An AI account after the free answers: 3 in 24 hours for each visitor, with a site key |
| Choice of model | The shop's | Depends on the visitor's account |

An example of the first column, for 1,000 questions. It **assumes** 5,000 input and 300 output tokens for each question. That is a guess, not a measurement of this demo.

| Model | Price per 1M tokens, input / output | 1,000 questions |
|---|---|---|
| gpt-6-luna | $0.10 / $0.50 | $0.65 |
| gpt-6.1-terra | $1.00 / $5.00 | $6.50 |
| gpt-6.2-sol | $2.00 / $10.00 | $13.00 |

Sources, checked on 27 December 2026: [OpenAI API pricing](https://developers.openai.com/api/docs/pricing) (standard, short context, no caching) and the [AI Connect README](https://github.com/tensorpass/aiconnect#readme).

At these prices, a small shop may find its own key simpler. AI Connect makes more sense as use grows, or when the owner wants no AI bill.

## Privacy

- **Visitor questions** go to the AI provider the visitor connects.
- **Free answers** go to free AI models through TensorPass, and some of those providers may train on the questions. They also use a hashed fingerprint of the visitor's device to count the limit. This demo has only fictional data, and visitors should not type personal details.
- **A site key**, once added, makes the page send TensorPass small usage signals: that the page loaded, that a visitor connected an account, and the address of the MCP server.

## Built with

[TensorPass AI Connect](https://github.com/tensorpass/aiconnect) 0.1.27, Next.js 16, React 19, FastAPI, the [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk) and SQLite.

Made by Touseef Ahmad. This is an independent demo, not a TensorPass product.
