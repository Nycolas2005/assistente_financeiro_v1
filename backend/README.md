# Backend

FastAPI backend for the Personal Finance Assistant.

## Local setup

Requires Python 3.12 and PostgreSQL. From PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Copy `.env.example` from the repository root to `.env` in the repository root. Pydantic Settings loads that file automatically. A `backend/.env` file can still override root values, but it is optional. Keep credentials and item IDs only in ignored environment files.

Start the complete development stack from the repository root:

```powershell
docker compose up --build
```

Or start the API directly after PostgreSQL is running:

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`. The OpenAPI interfaces are `/docs`, `/redoc`, and `/openapi.json`.

## Pluggy

The integration uses the official server-side flow: `POST /auth` exchanges `clientId` and `clientSecret` for an `apiKey`, which Pluggy documents as valid for two hours. The API key is cached in memory for that period, renewed after an authentication response, and never returned to clients or written to logs.

Set these values only in `backend/.env`:

```env
PLUGGY_BASE_URL=https://api.pluggy.ai
PLUGGY_CLIENT_ID=
PLUGGY_CLIENT_SECRET=
PLUGGY_ITEM_IDS=
```

`PLUGGY_ITEM_IDS` is a comma-separated list of authorized UUIDs. The MeuPluggy flow does not expose a general item listing endpoint, so the API reads only the item IDs explicitly configured in this variable. The implementation does not create connections, synchronize data, persist financial records, or use webhooks.

Available read-only routes:

```text
GET /api/v1/integrations/pluggy/items
GET /api/v1/integrations/pluggy/items/{item_id}
GET /api/v1/accounts
GET /api/v1/accounts/{account_id}
GET /api/v1/accounts/{account_id}/balance
GET /api/v1/accounts/credit-cards
GET /api/v1/transactions?account_id={account_id}&page=1&page_size=50
GET /api/v1/transactions/{transaction_id}
GET /api/v1/dashboard/summary
```

Provider credentials and API keys stay server-side. Responses expose only internal Pydantic contracts and avoid raw provider payloads or sensitive account data.

Sources: [Pluggy Quickstart](https://docs.pluggy.ai/pt/docs/quickstart) and [MeuPluggy personal use](https://docs.pluggy.ai/pt/docs/guides/meu-pluggy-personal-use).

## Checks

```powershell
python -m pytest
python -m ruff check .
```

The database session is asynchronous and migrations remain configured without financial tables.
