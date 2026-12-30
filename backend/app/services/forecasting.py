from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

REQUIRED = {"date", "flower", "market", "modal_price"}
def load_history(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing: raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    df["date"] = pd.to_datetime(df.date, errors="coerce")
    df["modal_price"] = pd.to_numeric(df.modal_price, errors="coerce")
    df = df.dropna(subset=["date", "modal_price"])
    df = df[df.modal_price > 0].copy()
    df["flower"] = df.flower.astype(str).str.strip()
    df["market"] = df.market.astype(str).str.strip()
    return df.sort_values("date")

def features(df):
    x = pd.DataFrame(index=df.index)
    x["weekday"] = df.date.dt.dayofweek
    x["month"] = df.date.dt.month
    x["dayofyear"] = df.date.dt.dayofyear
    x["lag1"] = df.modal_price.shift(1)
    x["lag7"] = df.modal_price.shift(7)
    x["mean7"] = df.modal_price.shift(1).rolling(7).mean()
    x["mean30"] = df.modal_price.shift(1).rolling(30, min_periods=14).mean()
    return x.replace([np.inf, -np.inf], np.nan)

def predict(history, flower, market, horizon):
    if not 1 <= horizon <= 14: raise ValueError("horizon must be between 1 and 14")
    d = history[(history.flower.str.casefold() == flower.casefold()) & (history.market.str.casefold() == market.casefold())].copy()
    d = d.drop_duplicates("date", keep="last").sort_values("date")
    if len(d) < 45: raise ValueError(f"Need at least 45 daily observations; found {len(d)}.")
    f = features(d); valid = f.notna().all(axis=1); X, y = f.loc[valid], d.loc[valid, "modal_price"]
    if len(X) < 20: raise ValueError("Not enough complete lag-feature rows.")
    split = max(1, int(len(X) * .8))
    model = RandomForestRegressor(n_estimators=180, min_samples_leaf=2, random_state=42)
    model.fit(X.iloc[:split], y.iloc[:split])
    mae = mean_absolute_error(y.iloc[split:], model.predict(X.iloc[split:]))
    model.fit(X, y)
    working = d[["date", "modal_price"]].copy(); output = []
    for _ in range(horizon):
        nxt = working.date.max() + pd.Timedelta(days=1)
        candidate = pd.concat([working, pd.DataFrame([{"date": nxt, "modal_price": np.nan}])], ignore_index=True)
        row = features(candidate).iloc[[-1]].fillna(X.median())
        value = max(0.0, float(model.predict(row[X.columns])[0]))
        output.append({"date": nxt.strftime("%Y-%m-%d"), "predicted_modal_price": round(value, 2)})
        working = pd.concat([working, pd.DataFrame([{"date": nxt, "modal_price": value}])], ignore_index=True)
    unit = str(d.unit.dropna().iloc[-1]) if "unit" in d and d.unit.notna().any() else "unit not specified"
    return {"flower": flower, "market": market, "unit": unit, "history_rows": len(d), "validation_mae": round(float(mae), 2), "model": "RandomForest baseline", "forecast": output}
