"""Reusable validation helpers for flower-price observations."""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {"date", "flower", "market", "modal_price"}


def validate_columns(columns: object) -> list[str]:
    """Return required columns missing from a CSV header."""
    return sorted(REQUIRED_COLUMNS.difference(set(columns)))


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
    valid = dates.notna() & prices.notna() & prices.gt(0)
    clean_dates = dates[valid]
    return {
        "rows": total,
        "valid_rows": int(valid.sum()),
        "invalid_rows": int((~valid).sum()),
        "flowers": int(frame.loc[valid, "flower"].nunique()),
        "markets": int(frame.loc[valid, "market"].nunique()),
        "date_start": clean_dates.min().strftime("%Y-%m-%d") if not clean_dates.empty else None,
        "date_end": clean_dates.max().strftime("%Y-%m-%d") if not clean_dates.empty else None,
    }
