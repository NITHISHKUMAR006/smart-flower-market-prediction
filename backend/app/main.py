"""FastAPI application exposing market metadata and forecasts."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.schemas.forecast import ForecastRequest
from app.services.data_quality import summarize_history
from app.services.forecasting import load_history, predict
from app.services.llm import explain
from app.services.rag import retrieve_evidence

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Historical flower-market forecasting with evidence-grounded explanations.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


def _load_configured_history():
    path = Path(settings.price_csv_path)
    if not path.exists():
        return None
    try:
        return load_history(path)
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=f"Unable to read price dataset: {exc}") from exc


@app.get("/api/health")
def health():
    """Return service and dataset readiness without exposing secrets."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "dataset_configured": Path(settings.price_csv_path).exists(),
    }


@app.get("/api/markets")
def markets():
    """List flower and market values available in the configured dataset."""
    history = _load_configured_history()
    if history is None:
        return {"markets": [], "flowers": [], "data_available": False, "quality": None}
    return {
        "markets": sorted(history["market"].unique().tolist()),
        "flowers": sorted(history["flower"].unique().tolist()),
        "data_available": True,
        "quality": summarize_history(history),
    }


@app.post("/api/forecast")
async def create_forecast(request: ForecastRequest):
    """Generate a forecast and return historical evidence separately."""
    history = _load_configured_history()
    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Add verified observations to datasets/flower_prices.csv first.",
        )
    try:
        result = predict(history, request.flower, request.market, request.horizon_days)
        evidence = retrieve_evidence(
            history,
            request.flower,
            request.market,
            result["forecast"][0]["date"],
        )
        explanation = await explain(result, evidence, settings)
        return {
            "forecast": result,
            "evidence": evidence,
            "explanation": explanation,
            "warning": "Forecast is an estimate, not a guaranteed market price.",
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
