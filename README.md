# Smart Flower Market Prediction

A full-stack flower-market intelligence application with a React dashboard, FastAPI
forecast service, historical evidence retrieval and optional LLM explanations.

## Repository structure

- `frontend/`: React + Vite dashboard
- `backend/`: FastAPI, data validation, forecasting and evidence retrieval
- `database/`: PostgreSQL reference schema
- `datasets/`: CSV template for verified historical observations
- `ai_price_prediction/`: earlier prototype retained for reference
- `docs/`: architecture, data quality and setup notes

## Run locally

### Backend (Windows PowerShell, from repository root)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
Copy-Item backend/.env.example backend/.env
$env:PRICE_CSV_PATH="datasets/flower_prices.csv"
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### Backend (macOS/Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
export PRICE_CSV_PATH="datasets/flower_prices.csv"
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the dashboard at `http://localhost:5173` and API documentation at
`http://127.0.0.1:8000/docs`. Use `VITE_API_URL` if the API runs elsewhere.

Copy `datasets/flower_prices_template.csv` to `datasets/flower_prices.csv`
and add verified records. No real market data is bundled. Dashboard trend values
are illustrative. PostgreSQL schema is supplied, but the current forecast API
reads CSV; database persistence is a later integration milestone.

## Quality checks

```bash
ruff check backend/app backend/tests
(cd backend && pytest)
(cd frontend && npm run lint && npm test && npm run build)
```

## Trust and evaluation

The forecasting service calculates numeric estimates. Retrieval returns historical
context. The optional LLM only explains supplied evidence and does not change prices.
Evaluate with chronological holdouts and compare MAE/RMSE against a seasonal-naive
baseline. Forecasts are estimates, not guaranteed market prices.
