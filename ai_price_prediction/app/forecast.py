"""Baseline time-series forecasting for flower modal prices."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


REQUIRED = {"date", "flower", "market", "modal_price"}


def load_history(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["modal_price"] = pd.to_numeric(df["modal_price"], errors="coerce")
    df = df.dropna(subset=["date", "modal_price"])
    df = df[df["modal_price"] > 0].copy()
    df["flower"] = df["flower"].astype(str).str.strip()
    df["market"] = df["market"].astype(str).str.strip()
    return df.sort_values("date")


def _features(df: pd.DataFrame) -> pd.DataFrame:
    x = pd.DataFrame(index=df.index)
    x["dayofweek"] = df["date"].dt.dayofweek
    x["dayofyear"] = df["date"].dt.dayofyear
    x["month"] = df["date"].dt.month
    x["year"] = df["date"].dt.year
    x["lag_1"] = df["modal_price"].shift(1)
    x["lag_7"] = df["modal_price"].shift(7)
    x["rolling_7"] = df["modal_price"].shift(1).rolling(7, min_periods=7).mean()
    x["rolling_30"] = df["modal_price"].shift(1).rolling(30, min_periods=14).mean()
    if "arrivals_kg" in df.columns:
        x["arrivals_kg"] = pd.to_numeric(df["arrivals_kg"], errors="coerce")
    return x.replace([np.inf, -np.inf], np.nan)


def forecast_flower(
    history: pd.DataFrame, flower: str, market: str, horizon_days: int = 3
) -> dict:
    if horizon_days < 1 or horizon_days > 14:
        raise ValueError("horizon_days must be between 1 and 14")

    df = history[
        history["flower"].str.casefold().eq(flower.casefold())
        & history["market"].str.casefold().eq(market.casefold())
    ].sort_values("date").copy()
    df = df.drop_duplicates(subset=["date"], keep="last")
    if len(df) < 45:
        raise ValueError(
            f"Need at least 45 clean daily observations for {flower} in {market}; "
            f"found {len(df)}."
        )

    feature_frame = _features(df)
    valid = feature_frame.notna().all(axis=1)
    X, y = feature_frame.loc[valid], df.loc[valid, "modal_price"]
    if len(X) < 15:
        raise ValueError("Not enough usable rows after creating lag features.")

    # Chronological holdout gives a simple, leakage-aware quality estimate.
    split = max(int(len(X) * 0.8), 1)
    if len(X) - split < 2:
        split = len(X) - 2
    model = RandomForestRegressor(
        n_estimators=250, min_samples_leaf=2, random_state=42, n_jobs=-1
    )
    model.fit(X.iloc[:split], y.iloc[:split])
    validation_prediction = model.predict(X.iloc[split:])
    validation_mae = float(mean_absolute_error(y.iloc[split:], validation_prediction))

    # Refit on all valid observations for the operational forecast.
    model.fit(X, y)
    working = df.copy()
    predictions = []
    for step in range(1, horizon_days + 1):
        next_date = working["date"].max() + pd.Timedelta(days=1)
        next_row = pd.DataFrame([{
            "date": next_date,
            "modal_price": np.nan,
            "arrivals_kg": (
                float(pd.to_numeric(working["arrivals_kg"], errors="coerce").dropna().tail(7).mean())
                if "arrivals_kg" in working.columns
                and pd.to_numeric(working["arrivals_kg"], errors="coerce").notna().any()
                else np.nan
            ),
        }])
        combined = pd.concat([working, next_row], ignore_index=True)
        row_features = _features(combined).iloc[[-1]]
        # Fill unavailable future arrivals with the recent median, if used.
        row_features = row_features.fillna(X.median(numeric_only=True))
        estimate = max(0.0, float(model.predict(row_features[X.columns])[0]))
        predictions.append({
            "date": next_date.strftime("%Y-%m-%d"),
            "predicted_modal_price": round(estimate, 2),
        })
        next_row.loc[0, "modal_price"] = estimate
        working = pd.concat([working, next_row], ignore_index=True)

    unit = str(df["unit"].dropna().iloc[-1]) if "unit" in df.columns and df["unit"].notna().any() else "unspecified"
    return {
        "flower": flower,
        "market": market,
        "unit": unit,
        "history_rows": int(len(df)),
        "validation_mae": round(validation_mae, 2),
        "validation_note": "Chronological holdout MAE; not a guaranteed prediction interval.",
        "forecast": predictions,
    }
