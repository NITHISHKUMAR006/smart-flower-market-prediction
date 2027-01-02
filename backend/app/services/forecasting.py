from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from app.services.data_quality import validate_columns

MIN_HISTORY_ROWS = 45
MAX_HORIZON_DAYS = 14


def load_history(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Price dataset not found: {path}")
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("Price dataset is empty.") from exc

    missing = validate_columns(df.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    df["modal_price"] = pd.to_numeric(df["modal_price"], errors="coerce")
    df["flower"] = df["flower"].astype("string").str.strip()
    df["market"] = df["market"].astype("string").str.strip()
    df = df.dropna(subset=["date", "modal_price", "flower", "market"])
    df = df[
        np.isfinite(df["modal_price"])
        & df["modal_price"].gt(0)
        & df["flower"].ne("")
        & df["market"].ne("")
    ]
    if df.empty:
        raise ValueError("Dataset contains no valid positive-price observations.")

    keys = ["date", "flower", "market"]
    aggregations = {"modal_price": "median"}
    for column in ("min_price", "max_price", "arrivals_kg"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
            df[column] = df[column].where(np.isfinite(df[column]), np.nan)
            if column in {"min_price", "max_price"}:
                df[column] = df[column].where(df[column] > 0, np.nan)
            elif column == "arrivals_kg":
                df[column] = df[column].where(df[column] >= 0, np.nan)
            aggregations[column] = "median"

    if {"min_price", "max_price"}.issubset(df.columns):
        invalid_range = (
            df["min_price"].notna()
            & df["max_price"].notna()
            & df["min_price"].gt(df["max_price"])
        )
        df.loc[invalid_range, ["min_price", "max_price"]] = np.nan

    for column in ("unit", "source"):
        if column in df.columns:
            aggregations[column] = "last"

    return (
        df.groupby(keys, as_index=False, dropna=False)
        .agg(aggregations)
        .sort_values(keys)
        .reset_index(drop=True)
    )


def features(df: pd.DataFrame) -> pd.DataFrame:
    result = pd.DataFrame(index=df.index)
    result["weekday"] = df["date"].dt.dayofweek
    result["month"] = df["date"].dt.month
    result["dayofyear"] = df["date"].dt.dayofyear
    prior = df["modal_price"].shift(1)
    result["lag1"] = prior
    result["lag7"] = df["modal_price"].shift(7)
    result["mean7"] = prior.rolling(7, min_periods=7).mean()
    result["mean30"] = prior.rolling(30, min_periods=14).mean()
    return result.replace([np.inf, -np.inf], np.nan)


def predict(history: pd.DataFrame, flower: str, market: str, horizon: int) -> dict:
    if not 1 <= horizon <= MAX_HORIZON_DAYS:
        raise ValueError(f"horizon must be between 1 and {MAX_HORIZON_DAYS}")
    flower, market = flower.strip(), market.strip()
    if not flower or not market:
        raise ValueError("flower and market must not be blank")

    selected = history[
        history["flower"].str.casefold().eq(flower.casefold())
        & history["market"].str.casefold().eq(market.casefold())
    ].copy()
    selected = selected.sort_values("date").reset_index(drop=True)
    if len(selected) < MIN_HISTORY_ROWS:
        raise ValueError(
            f"Need at least {MIN_HISTORY_ROWS} daily observations; found {len(selected)}."
        )

    feature_frame = features(selected)
    valid = feature_frame.notna().all(axis=1)
    x = feature_frame.loc[valid]
    y = selected.loc[valid, "modal_price"]
    if len(x) < 20:
        raise ValueError("Not enough complete lag-feature rows for training.")

    split = min(max(int(len(x) * 0.8), 1), len(x) - 1)
    model = RandomForestRegressor(
        n_estimators=180, min_samples_leaf=2, random_state=42, n_jobs=-1
    )
    model.fit(x.iloc[:split], y.iloc[:split])
    validation_mae = mean_absolute_error(y.iloc[split:], model.predict(x.iloc[split:]))
    model.fit(x, y)

    working = selected[["date", "modal_price"]].copy().reset_index(drop=True)
    output = []
    for _ in range(horizon):
        next_date = working["date"].max() + pd.Timedelta(days=1)
        candidate = pd.concat(
            [working, pd.DataFrame([{"date": next_date, "modal_price": np.nan}])],
            ignore_index=True,
        )
        row = features(candidate).iloc[[-1]].reindex(columns=x.columns).fillna(x.median())
        value = max(0.0, float(model.predict(row)[0]))
        output.append(
            {"date": next_date.strftime("%Y-%m-%d"), "predicted_modal_price": round(value, 2)}
        )
        working = pd.concat(
            [working, pd.DataFrame([{"date": next_date, "modal_price": value}])],
            ignore_index=True,
        )

    unit = (
        str(selected["unit"].dropna().iloc[-1])
        if "unit" in selected and selected["unit"].notna().any()
        else "unit not specified"
    )
    return {
        "flower": flower,
        "market": market,
        "unit": unit,
        "history_rows": int(len(selected)),
        "validation_mae": round(float(validation_mae), 2),
        "validation_method": "chronological 80/20 holdout",
        "model": "RandomForest baseline",
        "forecast": output,
    }
