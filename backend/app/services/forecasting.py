"""Time-series forecasting utilities for flower market prices."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from app.services.data_quality import validate_columns

MIN_HISTORY_ROWS = 45
MAX_HORIZON_DAYS = 14
FEATURE_COLUMNS = ("weekday", "month", "dayofyear", "lag1", "lag7", "mean7", "mean30")


def load_history(path: Path) -> pd.DataFrame:
    """Load and clean historical observations from a CSV file."""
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
    df = df[(df["modal_price"] > 0) & df["flower"].ne("") & df["market"].ne("")]
    if df.empty:
        raise ValueError("Dataset contains no valid positive-price observations.")

    # One observation per flower/market/date avoids arbitrary duplicate-row selection.
    keys = ["date", "flower", "market"]
    aggregations = {"modal_price": "median"}
    for column in ("min_price", "max_price", "arrivals_kg"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
            aggregations[column] = "median"
    if "unit" in df.columns:
        aggregations["unit"] = "last"
    if "source" in df.columns:
        aggregations["source"] = "last"
    df = df.groupby(keys, as_index=False, dropna=False).agg(aggregations)
    return df.sort_values(["flower", "market", "date"]).reset_index(drop=True)


def features(df: pd.DataFrame) -> pd.DataFrame:
    """Build lagged features using only observations before each target row."""
    x = pd.DataFrame(index=df.index)
    x["weekday"] = df["date"].dt.dayofweek
    x["month"] = df["date"].dt.month
    x["dayofyear"] = df["date"].dt.dayofyear
    prior_prices = df["modal_price"].shift(1)
    x["lag1"] = prior_prices
    x["lag7"] = df["modal_price"].shift(7)
    x["mean7"] = prior_prices.rolling(7, min_periods=7).mean()
    x["mean30"] = prior_prices.rolling(30, min_periods=14).mean()
    return x.replace([np.inf, -np.inf], np.nan)


def predict(history: pd.DataFrame, flower: str, market: str, horizon: int) -> dict:
    """Fit a chronological RandomForest baseline and recursively forecast prices."""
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
    x = feature_frame.loc[valid, list(FEATURE_COLUMNS)]
    y = selected.loc[valid, "modal_price"]
    if len(x) < 20:
        raise ValueError("Not enough complete lag-feature rows for training.")

    split = int(len(x) * 0.8)
    split = min(max(split, 1), len(x) - 1)
    model = RandomForestRegressor(
        n_estimators=180,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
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
        row = features(candidate).iloc[[-1]].reindex(columns=x.columns)
        row = row.fillna(x.median())
        value = max(0.0, float(model.predict(row)[0]))
        output.append(
            {"date": next_date.strftime("%Y-%m-%d"), "predicted_modal_price": round(value, 2)}
        )
        working = pd.concat(
            [working, pd.DataFrame([{"date": next_date, "modal_price": value}])],
            ignore_index=True,
        )

    unit = "unit not specified"
    if "unit" in selected.columns and selected["unit"].notna().any():
        unit = str(selected["unit"].dropna().iloc[-1])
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
