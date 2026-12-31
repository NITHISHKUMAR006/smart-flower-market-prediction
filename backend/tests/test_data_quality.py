import pandas as pd

from app.services.data_quality import summarize_history, validate_columns


def test_validate_columns_returns_sorted_missing_names():
    assert validate_columns(["date", "flower"]) == ["market", "modal_price"]


def test_summarize_history_reports_invalid_rows():
    frame = pd.DataFrame({
        "date": ["2026-01-01", "not-a-date"],
        "flower": ["Jasmine", "Rose"],
        "market": ["Salem", "Madurai"],
        "modal_price": [120, 50],
    })
    result = summarize_history(frame)
    assert result["rows"] == 2
    assert result["valid_rows"] == 1
    assert result["invalid_rows"] == 1
    assert result["date_start"] == "2026-01-01"


def test_summarize_empty_history():
    result = summarize_history(pd.DataFrame(columns=["date", "flower", "market", "modal_price"]))
    assert result["rows"] == 0
    assert result["date_start"] is None
