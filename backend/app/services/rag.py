"""Retrieve comparable historical observations as grounded evidence."""
import pandas as pd
def retrieve_evidence(history, flower, market, target_date, limit=5):
    d = history[(history.flower.str.casefold() == flower.casefold()) & (history.market.str.casefold() == market.casefold())].copy()
    if d.empty: return []
    target = pd.Timestamp(target_date)
    d["month_gap"] = (d.date.dt.month - target.month).abs()
    d["weekday_gap"] = (d.date.dt.dayofweek - target.dayofweek).abs()
    d["score"] = d.month_gap * 2 + d.weekday_gap * .5
    cols = [c for c in ["date", "modal_price", "min_price", "max_price", "arrivals_kg", "source"] if c in d]
    result = d.sort_values("score").head(limit)[cols].copy()
    result["date"] = result.date.dt.strftime("%Y-%m-%d")
    return result.to_dict("records")
