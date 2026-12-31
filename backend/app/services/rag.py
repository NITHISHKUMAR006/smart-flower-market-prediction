"""Retrieve comparable historical observations as grounded evidence."""
from __future__ import annotations

import pandas as pd


def retrieve_evidence(
    history: pd.DataFrame,
    flower: str,
    market: str,
    target_date: str | pd.Timestamp,
    limit: int = 5,
) -> list[dict]:
    """Return nearest calendar-pattern observations for one flower and market."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    required = {"date", "flower", "market", "modal_price"}
    missing = required.difference(history.columns)
    if missing:
        raise ValueError("History is missing columns: " + ", ".join(sorted(missing)))

    selected = history[
        history["flower"].astype(str).str.casefold().eq(flower.strip().casefold())
        & history["market"].astype(str).str.casefold().eq(market.strip().casefold())
    ].copy()
    if selected.empty:
        return []

    target = pd.Timestamp(target_date)
    selected["date"] = pd.to_datetime(selected["date"], errors="coerce")
    selected = selected.dropna(subset=["date", "modal_price"])
    if selected.empty:
        return []

    # Circular month distance handles December/January similarity correctly.
    month_delta = (selected["date"].dt.month - target.month).abs()
    selected["month_gap"] = month_delta.where(month_delta <= 6, 12 - month_delta)
    weekday_delta = (selected["date"].dt.dayofweek - target.dayofweek).abs()
    selected["weekday_gap"] = weekday_delta.where(weekday_delta <= 3, 7 - weekday_delta)
    selected["score"] = selected["month_gap"] * 2 + selected["weekday_gap"] * 0.5

    columns = [
        column
        for column in ("date", "modal_price", "min_price", "max_price", "arrivals_kg", "source")
        if column in selected.columns
    ]
    result = selected.sort_values(["score", "date"], ascending=[True, False]).head(limit)[columns].copy()
    result["date"] = result["date"].dt.strftime("%Y-%m-%d")
    return result.where(pd.notna(result), None).to_dict("records")
