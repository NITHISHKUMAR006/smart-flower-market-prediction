import pandas as pd
import pytest

from app.services.forecasting import features, load_history, predict


def test_load_history_removes_invalid_rows(tmp_path):
    path = tmp_path / "prices.csv"
    pd.DataFrame(
        [
            {"date": "2026-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": 120},
            {"date": "bad-date", "flower": "Jasmine", "market": "Salem", "modal_price": 100},
            {"date": "2026-01-02", "flower": "Jasmine", "market": "Salem", "modal_price": 0},
            {"date": "2026-01-03", "flower": "Jasmine", "market": "Salem", "modal_price": float("inf")},
            {"date": "2026-01-04", "flower": "Jasmine", "market": "Salem", "modal_price": float("-inf")},
        ]
    ).to_csv(path, index=False)

    result = load_history(path)

    assert len(result) == 1
    assert result.iloc[0].modal_price == 120


def test_load_history_aggregates_duplicate_market_days(tmp_path):
    path = tmp_path / "prices.csv"
    pd.DataFrame(
        [
            {"date": "2026-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": 100},
            {"date": "2026-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": 120},
        ]
    ).to_csv(path, index=False)

    result = load_history(path)

    assert len(result) == 1
    assert result.iloc[0].modal_price == 110


def test_load_history_rejects_missing_columns(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame([{"date": "2026-01-01", "flower": "Rose"}]).to_csv(path, index=False)

    with pytest.raises(ValueError, match="Missing columns"):
        load_history(path)


def test_load_history_rejects_empty_csv(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        load_history(path)


def test_features_use_only_previous_prices():
    dates = pd.date_range("2026-01-01", periods=40)
    frame = pd.DataFrame({"date": dates, "modal_price": range(100, 140)})

    result = features(frame)

    assert result.loc[30, "lag1"] == 129
    assert result.loc[30, "mean7"] == pytest.approx(sum(range(123, 130)) / 7)


def test_forecast_requires_enough_history():
    dates = pd.date_range("2025-01-01", periods=20)
    data = pd.DataFrame(
        {"date": dates, "flower": "Jasmine", "market": "Salem", "modal_price": 100}
    )

    with pytest.raises(ValueError, match="45 daily observations"):
        predict(data, "Jasmine", "Salem", 3)


def test_forecast_rejects_invalid_horizon():
    with pytest.raises(ValueError, match="horizon"):
        predict(pd.DataFrame(), "Jasmine", "Salem", 0)


def test_forecast_rejects_blank_flower_or_market():
    with pytest.raises(ValueError, match="must not be blank"):
        predict(pd.DataFrame(), " ", "Salem", 3)


def test_load_history_converts_infinite_optional_values_to_missing(tmp_path):
    path = tmp_path / "optional-values.csv"
    pd.DataFrame(
        [
            {
                "date": "2026-01-01",
                "flower": "Jasmine",
                "market": "Salem",
                "modal_price": 120,
                "min_price": float("-inf"),
                "max_price": float("inf"),
                "arrivals_kg": float("inf"),
            }
        ]
    ).to_csv(path, index=False)

    result = load_history(path)

    assert pd.isna(result.loc[0, "min_price"])
    assert pd.isna(result.loc[0, "max_price"])
    assert pd.isna(result.loc[0, "arrivals_kg"])

def test_load_history_rejects_invalid_optional_ranges_and_negative_arrivals(tmp_path):
    path = tmp_path / "invalid-optional.csv"
    pd.DataFrame(
        [
            {
                "date": "2026-01-01",
                "flower": "Jasmine",
                "market": "Salem",
                "modal_price": 120,
                "min_price": 150,
                "max_price": 100,
                "arrivals_kg": -10,
            },
            {
                "date": "2026-01-02",
                "flower": "Jasmine",
                "market": "Salem",
                "modal_price": 130,
                "min_price": 0,
                "max_price": 160,
                "arrivals_kg": 0,
            },
        ]
    ).to_csv(path, index=False)

    result = load_history(path).sort_values("date").reset_index(drop=True)

    assert pd.isna(result.loc[0, "min_price"])
    assert pd.isna(result.loc[0, "max_price"])
    assert pd.isna(result.loc[0, "arrivals_kg"])
    assert pd.isna(result.loc[1, "min_price"])
    assert result.loc[1, "max_price"] == 160
    assert result.loc[1, "arrivals_kg"] == 0

