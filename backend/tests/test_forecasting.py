import pandas as pd
import pytest
from app.services.forecasting import load_history, predict

def test_load_history_removes_invalid_rows(tmp_path):
    path = tmp_path / "prices.csv"
    pd.DataFrame([
        {"date":"2026-01-01","flower":"Jasmine","market":"Salem","modal_price":120},
        {"date":"bad-date","flower":"Jasmine","market":"Salem","modal_price":100},
        {"date":"2026-01-02","flower":"Jasmine","market":"Salem","modal_price":0},
    ]).to_csv(path,index=False)
    result = load_history(path)
    assert len(result) == 1
    assert result.iloc[0].modal_price == 120

def test_forecast_requires_enough_history():
    dates = pd.date_range("2025-01-01", periods=20)
    data = pd.DataFrame({"date":dates,"flower":"Jasmine","market":"Salem","modal_price":100})
    with pytest.raises(ValueError, match="45 daily observations"):
        predict(data,"Jasmine","Salem",3)
