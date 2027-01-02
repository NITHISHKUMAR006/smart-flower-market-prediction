import pandas as pd
import pytest

from app.services.rag import retrieve_evidence


def test_retrieve_evidence_filters_flower_and_market():
    history = pd.DataFrame(
        [
            {"date": "2025-12-20", "flower": "Jasmine", "market": "Salem", "modal_price": 100, "source": "A"},
            {"date": "2025-12-27", "flower": "Jasmine", "market": "Salem", "modal_price": 110, "source": "B"},
            {"date": "2025-12-27", "flower": "Rose", "market": "Salem", "modal_price": 200, "source": "C"},
        ]
    )

    result = retrieve_evidence(history, "jasmine", "salem", "2026-01-03", limit=5)

    assert len(result) == 2
    assert all(row["date"].startswith("2025-") for row in result)


def test_retrieve_evidence_handles_no_match():
    history = pd.DataFrame(
        [{"date": "2025-01-01", "flower": "Rose", "market": "Salem", "modal_price": 200}]
    )

    assert retrieve_evidence(history, "Jasmine", "Salem", "2026-01-01") == []


def test_retrieve_evidence_requires_positive_limit():
    with pytest.raises(ValueError, match="limit"):
        retrieve_evidence(pd.DataFrame(), "Jasmine", "Salem", "2026-01-01", limit=0)


def test_retrieve_evidence_rejects_invalid_target_date():
    history = pd.DataFrame(
        [{"date": "2025-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": 100}]
    )

    with pytest.raises(ValueError, match="target_date"):
        retrieve_evidence(history, "Jasmine", "Salem", "not-a-date")


def test_retrieve_evidence_ignores_non_positive_prices():
    history = pd.DataFrame(
        [
            {"date": "2025-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": 0},
            {"date": "2025-01-02", "flower": "Jasmine", "market": "Salem", "modal_price": 100},
        ]
    )

    result = retrieve_evidence(history, "Jasmine", "Salem", "2026-01-01")

    assert len(result) == 1
    assert result[0]["modal_price"] == 100

def test_retrieve_evidence_ignores_infinite_prices():
    history = pd.DataFrame(
        [
            {"date": "2025-01-01", "flower": "Jasmine", "market": "Salem", "modal_price": float("inf")},
            {"date": "2025-01-02", "flower": "Jasmine", "market": "Salem", "modal_price": 100},
            {"date": "2025-01-03", "flower": "Jasmine", "market": "Salem", "modal_price": float("-inf")},
        ]
    )

    result = retrieve_evidence(history, "Jasmine", "Salem", "2026-01-01")

    assert len(result) == 1
    assert result[0]["modal_price"] == 100


