import pandas as pd
import pytest

from app.services.rag import retrieve_evidence


def test_retrieve_evidence_filters_flower_and_market():
    history = pd.DataFrame([
        {"date": "2025-12-20", "flower": "Jasmine", "market": "Salem", "modal_price": 100, "source": "A"},
        {"date": "2025-12-27", "flower": "Jasmine", "market": "Salem", "modal_price": 110, "source": "B"},
        {"date": "2025-12-27", "flower": "Rose", "market": "Salem", "modal_price": 200, "source": "C"},
    ])
    result = retrieve_evidence(history, "jasmine", "salem", "2026-01-03", limit=5)
    assert len(result) == 2
    assert all(row["date"].startswith("2025-") for row in result)


def test_retrieve_evidence_handles_no_match():
    history = pd.DataFrame([
        {"date": "2025-01-01", "flower": "Rose", "market": "Salem", "modal_price": 200}
    ])
    assert retrieve_evidence(history, "Jasmine", "Salem", "2026-01-01") == []


def test_retrieve_evidence_requires_positive_limit():
    with pytest.raises(ValueError, match="limit"):
        retrieve_evidence(pd.DataFrame(), "Jasmine", "Salem", "2026-01-01", limit=0)
