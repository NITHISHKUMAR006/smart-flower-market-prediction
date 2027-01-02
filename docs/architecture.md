# Architecture and setup

The application has a React/Vite frontend and a FastAPI backend. PostgreSQL reference
schema is stored in `database/schema.sql`; the current forecasting API reads the CSV
configured by `PRICE_CSV_PATH`.

Backend settings are loaded from `backend/.env` regardless of the shell's current
working directory. Set `CORS_ORIGINS` to a comma-separated list of explicit
HTTP(S) origins (for example, `http://localhost:5173`); wildcard origins are
rejected because credentialed CORS is enabled. Optional LLM providers must use
an HTTP(S) base URL.

## Request flow

1. The dashboard sends flower, market and horizon values to `POST /api/forecast`.
2. FastAPI validates the request with the Pydantic forecast schema.
3. The data loader validates required CSV columns, removes invalid observations and
   consolidates duplicate flower/market/date rows using the median modal price.
4. The forecasting service builds lag and rolling-window features and fits a
   RandomForest baseline using a chronological holdout for its reported MAE.
5. The evidence retriever selects comparable historical rows by flower, market,
   month and weekday.
6. An optional LLM may explain the result and evidence. It does not calculate or
   modify the numeric forecast.

## Backend setup

Create a Python virtual environment, install `backend/requirements.txt`, copy
`backend/.env.example` to `backend/.env`, set `PRICE_CSV_PATH` to
`datasets/flower_prices.csv`, then run from the repository root:

```powershell
uvicorn app.main:app --app-dir backend --reload --port 8000
```

## Frontend setup

```powershell
cd frontend
npm install
npm run dev
```

Set `VITE_API_URL` if the API is not at `http://127.0.0.1:8000`.
The frontend expects Node.js 18.18 or newer.

## Data requirements

Use `date`, `flower`, `market`, and `modal_price` as required columns.
Optional columns include `unit`, `min_price`, `max_price`, `arrivals_kg`,
and `source`. Keep units consistent and retain provenance. Invalid dates,
missing labels and non-positive prices are excluded. Do not commit restricted
or private datasets.

## Quality checks

From the repository root:

```powershell
ruff check backend/app backend/tests
cd backend
pytest
cd ..\frontend
npm run lint
npm test
npm run build
```

## Roadmap

Connect PostgreSQL persistence, build sourced-data ingestion, add rolling-origin
backtesting and compare against a seasonal-naive baseline, then add document
retrieval for verified market bulletins and agriculture reports.
