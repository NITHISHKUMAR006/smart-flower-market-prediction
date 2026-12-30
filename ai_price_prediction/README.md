# AI Flower Price Prediction (RAG + LLM)

An isolated starter module for forecasting flower market prices from historical trends and explaining the forecast with retrieved evidence.

## Architecture

1. **Historical data**: ingest daily market observations from CSV or a trusted mandi/market API.
2. **Forecast engine**: a supervised time-series baseline predicts the modal price. Start with lag/rolling features and compare against a seasonal-naive baseline. Later evaluate LightGBM/XGBoost/Prophet only with chronological validation.
3. **RAG retrieval**: retrieve similar historical market-days (same flower/market, season, weekday, recent price/arrival pattern). Return the source rows and dates as evidence.
4. **LLM explanation**: summarize the numeric forecast and retrieved evidence. The LLM must not invent or override the numeric forecast.
5. **API/UI**: expose forecast and explanation separately, including confidence/quality warnings and evidence.

## Folder map

- `app/main.py` — FastAPI endpoints.
- `app/forecast.py` — baseline forecasting logic.
- `app/rag.py` — evidence retrieval from historical rows.
- `app/llm.py` — optional OpenAI-compatible explanation adapter.
- `data/flower_prices_template.csv` — expected data columns.
- `.env.example` — optional LLM configuration.

## Setup

From the repository root:

```bash
cd ai_price_prediction
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8010
```

Open `http://127.0.0.1:8010/docs`.

Put verified historical observations in `data/flower_prices.csv` using the template columns. Do not use the template as real market data. Prices must use one consistent unit (for example, INR per kg) and market/flower names must be normalized.

## API

- `GET /health`
- `POST /forecast`

Example request:

```json
{
  "flower": "Jasmine",
  "market": "Salem",
  "horizon_days": 3
}
```

The endpoint returns a model forecast, retrieved historical evidence, and an optional LLM explanation. Forecasting requires enough clean historical rows; the service returns a clear error when data is missing or insufficient.

## Data quality and evaluation

- Collect at least 1–2 years of daily data if available; more history helps capture seasonality.
- Keep date, flower, market, unit, modal price, min/max price, arrivals, and source.
- Add festival/holiday flags, rainfall, temperature, and major local-event features only when sourced reliably.
- Deduplicate rows and flag missing/outlier values; never silently fill missing prices with zero.
- Use a time-based train/test split (never random split). Compare MAE, RMSE, and MAPE against a seasonal-naive baseline.
- Report prediction intervals/uncertainty only after calibrating them on held-out data.

## Important limitations

This is a starter baseline, not a production-ready financial/market guarantee. It does not include a live data feed or a trained model. RAG provides context, not causal proof. LLM output is explanatory only. Display data source, last-updated date, unit, and a low-data warning in the UI.

## Suggested next milestones

1. Add verified market datasets and ingestion scripts.
2. Build per-flower/per-market backtesting and baseline comparisons.
3. Upgrade retrieval to embeddings + FAISS/Chroma when you have useful text documents (market bulletins, reports, news).
4. Add an LLM provider, prompt/version logging, and grounded citations.
5. Integrate the API into the existing frontend after checking its current stack.
