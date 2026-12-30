"""FastAPI entry point for the AI flower-price prediction starter."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.forecast import forecast_flower, load_history
from app.llm import explain_forecast
from app.rag import retrieve_similar_days

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
DATA_PATH = Path(os.getenv("FLOWER_PRICE_DATA", str(ROOT / "data" / "flower_prices.csv")))
if not DATA_PATH.is_absolute():
    DATA_PATH = ROOT / DATA_PATH

app = FastAPI(
    title="AI Flower Price Prediction API",
    description="Historical time-series forecast with retrieved evidence and optional LLM explanation.",
    version="0.1.0",
)


class ForecastRequest(BaseModel):
    flower: str = Field(min_length=1, max_length=80)
    market: str = Field(min_length=1, max_length=100)
    horizon_days: int = Field(default=3, ge=1, le=14)


@app.get("/health")
def health():
    return {"status": "ok", "data_file_exists": DATA_PATH.exists()}


@app.post("/forecast")
async def create_forecast(request: ForecastRequest):
    if not DATA_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Historical data not found at {DATA_PATH}. Copy the CSV template and add verified observations.",
        )
    try:
        history = load_history(str(DATA_PATH))
        result = forecast_flower(
            history, request.flower.strip(), request.market.strip(), request.horizon_days
        )
        evidence = retrieve_similar_days(
            history, history["date"].max() + __import__("pandas").Timedelta(days=1),
            request.flower.strip(), request.market.strip()
        )
        explanation = await explain_forecast(result, evidence)
        return {
            "forecast": result,
            "retrieved_evidence": evidence,
            "llm_explanation": explanation,
            "llm_enabled": explanation is not None,
            "warning": "Forecast quality depends on the accuracy, coverage, and freshness of the supplied market data.",
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
