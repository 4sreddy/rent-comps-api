# Rent Comps API

[![Tests](https://github.com/4sreddy/rent-comps-api/actions/workflows/test.yml/badge.svg)](https://github.com/4sreddy/rent-comps-api/actions/workflows/test.yml)

A REST API for rent trends and 12-month rent growth forecasts in the 50 largest US metros.

**Live docs:** https://rent-comps-api.onrender.com/docs

It serves the data behind my [Rent Conviction Dashboard](https://rent-conviction.streamlit.app) ([code](https://github.com/4sreddy/rent-conviction-dashboard)), so other software can use it. The data is at the metro level. It does not cover individual properties.

## Try it

This shared demo key is public on purpose. It is read-only and limited to 60 requests a minute.

```bash
curl -H "X-API-Key: rc_beN_9Xi4OnX9DpnPWeuqgPc1lyTH_QCeQhVbT3MFDwk" \
  "https://rent-comps-api.onrender.com/v1/compare?metros=12420,19100"
```

You can also open the [live docs](https://rent-comps-api.onrender.com/docs), click **Authorize**, and paste the key. The first request can take about a minute, because the free server sleeps when idle.

Part of the response, for Austin:

```json
{
  "metro": {"cbsa_code": "12420", "name": "Austin, TX", "state": "TX"},
  "rent": 1567.34,
  "rent_yoy_pct": 1.608,
  "rent_change_5y_pct": -4.43,
  "jobs_yoy_pct": 2.081,
  "naive_forecast_pct": 1.60810942,
  "boosting_forecast_pct": 0.56172967
}
```

## Endpoints

| Endpoint | What it returns | Options |
|---|---|---|
| `GET /health` | Whether the API is running (no key needed) | |
| `GET /v1/metros` | The metros and their CBSA codes | `state`, `limit`, `offset` |
| `GET /v1/metros/{cbsa_code}/rent-trend` | Monthly rent and yearly growth | `start`, `end`, `limit`, `offset` |
| `GET /v1/metros/{cbsa_code}/forecast` | The latest forecast from both models | |
| `GET /v1/rankings` | Metros ranked by forecast rent growth | `model`, `label`, `limit`, `offset` |
| `GET /v1/compare` | 2 to 5 metros side by side | `metros` (required) |

Errors return JSON with a `detail` message:

| Code | Meaning |
|---|---|
| 401 | The API key is missing or invalid |
| 404 | The metro does not exist |
| 422 | A value in the request is not valid |
| 429 | Rate limit reached. The `Retry-After` header says how long to wait |
| 500 | Unexpected error. The message includes a request ID that matches the server log |

## How it works

```mermaid
flowchart LR
    A[Dashboard CSV files] --> B[Load script]
    B --> C[(Postgres on Neon)]
    C --> D[FastAPI on Render]
    D --> E[API key, rate limit, logging]
    E --> F[Client]
```

- **API:** Python, FastAPI, Pydantic, SQLAlchemy
- **Database:** Postgres
- **Tests:** pytest, run against a real Postgres database
- **Delivery:** Docker, GitHub Actions, Render

The load script maps Zillow metro names to CBSA codes and can be run again without creating duplicates. GitHub Actions runs the tests and builds the Docker image on every push.

## Design decisions

**Two forecasts instead of one.** The naive forecast carries current rent growth forward. The boosting forecast is a machine learning model. In my backtest, naive ranked metros better outside 2020-22 (0.72 rank correlation, compared with 0.55). Boosting had the lower average error overall (3.2 points, compared with 3.8), mostly because of 2022. Rankings use naive by default, and callers can choose either one.

**Hashed API keys.** The database stores only a SHA-256 hash of each key, so a leaked database does not expose working keys. Each key can be turned off without affecting the others.

**Missing data is `null`, not 0.** Metro records start in 2008, but rents start in 2015. A zero would look like a real rent and distort averages.

**Rate limiting in memory.** This is simple and works for one server. With several servers, the counts would need a shared store such as Redis.

**Limits on every list.** Results are paginated and comparisons stop at five metros, so no single request gets too large.

## Run it locally

You need [Docker](https://www.docker.com/).

```bash
git clone https://github.com/4sreddy/rent-comps-api.git
cd rent-comps-api
cp .env.example .env
docker compose up -d --build
docker compose exec api .venv/bin/python -m app.load_data
docker compose exec api .venv/bin/python -m app.create_key me
```

Open http://localhost:8001/docs and authorize with the key that the last command prints.

To run the tests, you also need [uv](https://docs.astral.sh/uv/):

```bash
uv run python -m pytest
```

## Limitations

- Data is loaded by hand after each dashboard update, so it can lag the latest release.
- Forecasts are estimates from a student project, not investment advice.
- Metro boundaries changed in 2023, so rent and job figures may cover slightly different areas in some metros.

## Data sources

- Rent: [Zillow Observed Rent Index (ZORI)](https://www.zillow.com/research/data/), provided by Zillow
- Jobs: US Bureau of Labor Statistics

Forecasts are my own and are not endorsed by Zillow.