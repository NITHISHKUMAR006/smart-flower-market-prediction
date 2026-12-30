"""Lightweight retrieval over historical market observations.

This first version uses structured similarity rather than embeddings. It is
transparent, deterministic, and can later be extended with vector search for
market reports and news documents.
"""
from __future__ import annotations

import pandas as pd


def retrieve_similar_days(
    history: pd.DataFrame,
    target_date: pd.Timestamp,
    flower: str,
    market: str,
    limit: int = 5,
) -> list[dict]:
    subset = history[
        history["flower"].str.casefold().eq(flower.casefold())
        & history["market"].str.casefold().eq(market.casefold())
    ].copy()
    if subset.empty:
        return []

    subset["date"] = pd.to_datetime(subset["date"], errors="coerce")
    subset = subset.dropna(subset=["date", "modal_price"])
    if subset.empty:
        return []

    # Similar calendar season + weekday, with recency as a tie-breaker.
    target_day = pd.Timestamp(target_date)
    subset["month_distance"] = (subset["date"].dt.month - target_day.month).abs()
    subset["weekday_distance"] = (subset["date"].dt.dayofweek - target_day.dayofweek).abs()
    subset["age_days"] = (target_day - subset["date"]).dt.days.abs()
    subset["similarity_score"] = (
        subset["month_distance"] * 2.0
        + subset["weekday_distance"] * 0.5
        + subset["age_days"] / 365.0
    )
    selected = subset.sort_values("similarity_score").head(limit)
    columns = [
        c for c in
        ["date", "flower", "market", "unit", "modal_price", "arrivals_kg", "source"]
        if c in selected.columns
    ]
    return selected[columns].assign(
        date=selected["date"].dt.strftime("%Y-%m-%d")
    ).to_dict(orient="records")
