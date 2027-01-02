"""Retrieve comparable historical observations as grounded evidence."""

import numpy as np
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
    if not flower.strip() or not market.strip():
        raise ValueError("flower and market must not be blank")

    required = {"date", "flower", "market", "modal_price"}
    missing = required.difference(history.columns)
    if missing:
        raise ValueError("History is missing columns: " + ", ".join(sorted(missing)))

    try:
        target = pd.Timestamp(target_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("target_date must be a valid date") from exc
    if pd.isna(target):
        raise ValueError("target_date must be a valid date")

    selected = history[
        history["flower"].astype(str).str.casefold().eq(flower.strip().casefold())
        & history["market"].astype(str).str.casefold().eq(market.strip().casefold())
    ].copy()
    if selected.empty:
        return []

    selected["date"] = pd.to_datetime(selected["date"], errors="coerce")
    selected["modal_price"] = pd.to_numeric(selected["modal_price"], errors="coerce")
    selected = selected.dropna(subset=["date", "modal_price"])
    selected = selected[np.isfinite(selected["modal_price"]) & selected["modal_price"].gt(0)]
    if selected.empty:
        return []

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
    result = selected.sort_values(
        ["score", "date"], ascending=[True, False]
    ).head(limit)[columns].copy()
    result["date"] = result["date"].dt.strftime("%Y-%m-%d")
    return result.astype(object).where(pd.notna(result), None).to_dict("records")
