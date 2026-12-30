# Smart Flower Market Prediction
A full-stack flower-market intelligence application with React, FastAPI, PostgreSQL schema, historical forecasting, evidence retrieval and optional LLM explanations.

## Structure
- frontend/: React + Vite responsive dashboard
- backend/: FastAPI, forecasting, RAG retrieval and LLM adapter
- database/: PostgreSQL schema and seed reference
- datasets/: CSV template for verified historical observations
- ai_price_prediction/: earlier prototype retained for reference
- docs/: architecture and local setup

## Run locally
Backend (Windows PowerShell, from repository root):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
Copy-Item backend/.env.example backend/.env
$env:PRICE_CSV_PATH="datasets/flower_prices.csv"
uvicorn app.main:app --app-dir backend --reload --port 8000
```
Frontend:
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and API docs at http://127.0.0.1:8000/docs.

Copy datasets/flower_prices_template.csv to datasets/flower_prices.csv and add verified records. No real market data is bundled. The dashboard trend values are illustrative. PostgreSQL schema is supplied; the current forecast API reads CSV while database persistence is a later integration milestone.

## Trust and evaluation
The forecasting service calculates numeric estimates. Retrieval returns historical context. The LLM only explains supplied evidence. Evaluate with chronological holdouts and compare MAE/RMSE to a seasonal-naive baseline. Forecasts are not guaranteed market prices.
