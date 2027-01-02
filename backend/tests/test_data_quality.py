import pandas as pd

from app.services.data_quality import summarize_history, validate_columns


def test_validate_columns_returns_sorted_missing_names():
    assert validate_columns(["date", "flower"]) == ["market", "modal_price"]


def test_summarize_history_reports_invalid_rows():
    frame = pd.DataFrame(
        {
            "date": ["2026-01-01", "not-a-date"],
            "flower": ["Jasmine", "Rose"],
            "market": ["Salem", "Madurai"],
            "modal_price": [120, 50],
        }
    )

    result = summarize_history(frame)

    assert result["rows"] == 2
    assert result["valid_rows"] == 1
    assert result["invalid_rows"] == 1
    assert result["date_start"] == "2026-01-01"


def test_summarize_history_counts_blank_labels_as_invalid():
    frame = pd.DataFrame(
        {
            "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
            "flower": ["Jasmine", " ", "Rose"],
            "market": ["Salem", "Salem", ""],
            "modal_price": [120, 90, 80],
        }
    )

    result = summarize_history(frame)

    assert result["valid_rows"] == 1
    assert result["invalid_rows"] == 2
    assert result["flowers"] == 1
    assert result["markets"] == 1


def test_summarize_history_rejects_infinite_prices():
    frame = pd.DataFrame(
        {
            "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
            "flower": ["Jasmine", "Jasmine", "Jasmine"],
            "market": ["Salem", "Salem", "Salem"],
            "modal_price": [120, float("inf"), float("-inf")],
        }
    )

    result = summarize_history(frame)

    assert result["valid_rows"] == 1
    assert result["invalid_rows"] == 2


def test_summarize_empty_history():
    frame = pd.DataFrame(columns=["date", "flower", "market", "modal_price"])

    result = summarize_history(frame)

    assert result["rows"] == 0
    assert result["date_start"] is None
    assert result["date_end"] is None
