

# ---------------------------------------------------- Project APIs(requests), Pagnation. Auth Header -------------------------------------------------

# Project 1: folder material/etl_pipeline/Pipeline1 (API to postgres loading).

# -----------------------------------------------------------------
# Project 2: Pokémon loader (pagination)

# API: PokeAPI, free with no key. Docs: https://pokeapi.co/docs/v2
# New skills: next-URL pagination, offset/limit, a `while url:` loop, a max-page guard, `Session`, retries with backoff.

# What to build
# 1. Call `https://pokeapi.co/api/v2/pokemon?limit=100`. The response has `count`, `next`, `previous` and `results`. `results` only holds each Pokémon's `name` and a detail `url`.
# 2. Write a loop that follows `next` until it is `None`, collecting every page of the list.
# 3. For each Pokémon, call its detail URL to get `id`, `height`, `weight`, `base_experience` and types. Because that is one request per Pokémon, it forces you to use a `Session` and be polite with `time.sleep`.
# 4. Land the raw JSON in `bronze/`, flatten it, and load `pokemon` and `pokemon_types` tables into Postgres.

# Checklist
# - After loading, `SELECT COUNT(*)` should match the `count` field from the API. If it doesn't, your pagination lost data.
# - Do the same job a second time using `limit` and `offset` instead of following `next`, so you've practised both styles.
# - Cache the detail responses on disk so a re-run doesn't call the API again for the same Pokémon.
# - Add `timeout`, `raise_for_status()` and the `Retry` adapter.


# -----------------------------------------------------------------
# Project 3: GitHub repo analytics (Bearer token, Link header, rate limits)

# API: GitHub REST API. Docs: https://docs.github.com/en/rest
# Pagination guide: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
# Create a token: https://github.com/settings/tokens (a fine-grained token with read-only public access is enough)
# New skills: `Authorization: Bearer <token>`, `Link` header pagination via `response.links`, rate-limit headers, secrets in `.env`.

# What to build
# 1. Pick a repo with plenty of history (for example `pandas-dev/pandas` or `apache/airflow`).
# 2. Pull `GET /repos/{owner}/{repo}/issues?state=all&per_page=100` and page through it by following `response.links["next"]`. Try 10 or 20 pages first, because the full history is huge.
# 3. Also pull commits and contributors for the same repo.
# 4. Load `issues`, `commits` and `contributors` tables, then write 3 to 5 SQL queries: issues opened per month, top contributors, average time to close.

# Checklist
# - Run once without a token and once with it, and compare the `x-ratelimit-limit` and `x-ratelimit-remaining`response headers. This is the clearest way to see why authentication matters.
# - Read and log the rate-limit headers on every response. Sleep until reset when `remaining` reaches 0.
# - Break it on purpose: use a wrong token and note the `401`, then a token without enough permissions and note the `403`.
# - The token goes in `.env` and never in code. Don't print the `Authorization` header.


# -----------------------------------------------------------------
# Project 4: Crypto price tracker with incremental loads (API key, params, watermark)

# API: CoinGecko. Auth docs: https://docs.coingecko.com/demo/reference/authentication
# Get a free Demo key: https://www.coingecko.com/en/api/pricing
# New skills: API key in a custom header, `params=`, page-number pagination, scheduled runs, upsert, and avoiding duplicates.

# What to build
# 1. Send the key as the `x-cg-demo-api-key` header. The docs recommend the header over the query string, and the Demo plan is limited to around 30 calls per minute, and that varies with traffic. docs.coingecko.comdocs.coingecko.com
# 2. Call `/coins/markets` with `params={"vs_currency": "usd", "per_page": 100, "page": 1}` and page through the top few hundred coins using `page += 1`.
# 3. Store each run as a snapshot with a `fetched_at` timestamp, so you build price history over time.
# 4. Add `/coins/{id}/market_chart` for a few coins to backfill history.
# 5. Schedule it, either with `cron` on your Mac or a simple loop, to run every hour or every day for a few days.

# Checklist
# - Make it idempotent: re-running the same job must not create duplicates. Use a primary key like `(coin_id, fetched_at)` and `INSERT ... ON CONFLICT DO NOTHING` or an upsert, instead of `if_exists='replace'`.
# - Keep a watermark table that records the last successful run, and update it only after the load succeeds.
# - Handle `429` by reading `Retry-After` and backing off. Note that CoinGecko's docs say all requests count against your per-minute limit, including those that return 4xx and 5xx errors, so don't retry in a tight loop. docs.coingecko.com
# - There is also a keyless mode, but it is limited to about 5 calls per minute, so use the key. docs.coingecko.com

# -----------------------------------------------------------------
# Project 5: Twitch streams pipeline (OAuth2 token plus cursor pagination)

# API: Twitch Helix API. Pagination and rate-limit guide: https://dev.twitch.tv/docs/api/guide
# Authentication docs: https://dev.twitch.tv/docs/authentication
# Register an app (get a client ID and secret): https://dev.twitch.tv/console
# New skills: the OAuth2 client credentials flow, a two-header auth scheme, cursor pagination, token expiry.

# What to build
# 1. Get an app access token by sending a `POST` with your client ID, client secret and `grant_type=client_credentials` to Twitch's token endpoint (see the authentication docs above). It returns an `access_token` and `expires_in`.
# 2. Call `GET https://api.twitch.tv/helix/streams?first=100`. Every request needs two headers: `Authorization: Bearer <token>` and `Client-Id: <your client id>`.
# 3. Twitch uses cursor pagination. If another page is available, the response includes a `pagination` object holding a `cursor`, and you pass that value as the `after` query parameter. Loop until the cursor is gone. dev.twitch.tv
# 4. Also pull `/helix/games/top` and join streams to games in SQL.
# 5. Load `streams` and `games` snapshots into Postgres, with a timestamp on each run.

# Checklist
# - A gotcha to handle: according to Twitch's docs for some endpoints, the last page may still include a cursor, and the page after it comes back empty. So your stop condition must handle both "no cursor" and "empty `data`". dev.twitch.tv
# - Cache the token and its expiry. If you get a `401` mid-run, fetch a new token and retry once, as in section 7.3 of the notes.
# - Put the client ID and secret in `.env`.
# - Break it on purpose: send the wrong `Client-Id` and see which status you get.