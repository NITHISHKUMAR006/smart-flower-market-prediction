# Architecture and setup
Frontend: React/Vite at localhost:5173. Backend: FastAPI at localhost:8000. PostgreSQL schema is in database/schema.sql; current forecasting reads a CSV dataset. Forecast service creates lag and rolling-window features and fits a RandomForest baseline. RAG retrieves comparable observations by flower, market, month and weekday. Optional LLM produces a grounded explanation without changing the numeric forecast.

## Backend setup
Create a Python virtual environment, install backend/requirements.txt, copy backend/.env.example to backend/.env, set PRICE_CSV_PATH to datasets/flower_prices.csv, then run:
```powershell
uvicorn app.main:app --app-dir backend --reload --port 8000
```
## Frontend setup
```powershell
cd frontend
npm install
npm run dev
```
Set VITE_API_URL if the API is not at http://127.0.0.1:8000.

## Data requirements
Use date, flower, market, unit, modal_price and optional min_price, max_price, arrivals_kg, source. Keep units consistent and retain provenance. Do not silently impute missing prices. Do not commit restricted or private data.

## Roadmap
Connect PostgreSQL persistence, build sourced-data ingestion, add chronological backtesting, then add embedding-based retrieval for verified market bulletins and agriculture reports.
