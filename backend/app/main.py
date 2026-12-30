from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.schemas.forecast import ForecastRequest
from app.services.forecasting import load_history, predict
from app.services.rag import retrieve_evidence
from app.services.llm import explain

app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"status": "ok", "service": settings.app_name}

@app.get("/api/markets")
def markets():
    path = Path(settings.price_csv_path)
    if not path.exists():
        return {"markets": [], "flowers": [], "data_available": False}
    df = load_history(path)
    return {"markets": sorted(df.market.unique().tolist()), "flowers": sorted(df.flower.unique().tolist()), "data_available": True}

@app.post("/api/forecast")
async def create_forecast(request: ForecastRequest):
    path = Path(settings.price_csv_path)
    if not path.exists():
        raise HTTPException(404, "Add verified observations to datasets/flower_prices.csv first.")
    try:
        history = load_history(path)
        result = predict(history, request.flower, request.market, request.horizon_days)
        evidence = retrieve_evidence(history, request.flower, request.market, result["forecast"][0]["date"])
        explanation = await explain(result, evidence, settings)
        return {"forecast": result, "evidence": evidence, "explanation": explanation,
                "warning": "Forecast is an estimate, not a guaranteed market price."}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
