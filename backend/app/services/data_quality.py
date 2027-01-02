"""Reusable validation helpers for flower-price observations."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {"date", "flower", "market", "modal_price"}


def validate_columns(columns: Iterable[str]) -> list[str]:
    """Return required columns missing from a CSV header."""
    return sorted(REQUIRED_COLUMNS.difference(columns))


def summarize_history(frame: pd.DataFrame) -> dict[str, object]:
    """Return a compact quality report without changing the input frame."""
    total = int(len(frame))
    if total == 0:
        return {
            "rows": 0,
            "valid_rows": 0,
            "invalid_rows": 0,
            "flowers": 0,
            "markets": 0,
            "date_start": None,
            "date_end": None,
        }

    dates = pd.to_datetime(frame["date"], errors="coerce")
    prices = pd.to_numeric(frame["modal_price"], errors="coerce")
    flowers = frame["flower"].astype("string").str.strip()
    markets = frame["market"].astype("string").str.strip()
    valid = (
        dates.notna()
        & prices.notna()
        & np.isfinite(prices)
        & prices.gt(0)
        & flowers.notna()
        & flowers.ne("")
        & markets.notna()
        & markets.ne("")
    )
    clean_dates = dates[valid]
    return {
        "rows": total,
        "valid_rows": int(valid.sum()),
        "invalid_rows": int((~valid).sum()),
        "flowers": int(flowers[valid].nunique()),
        "markets": int(markets[valid].nunique()),
        "date_start": clean_dates.min().strftime("%Y-%m-%d") if not clean_dates.empty else None,
        "date_end": clean_dates.max().strftime("%Y-%m-%d") if not clean_dates.empty else None,
    }
