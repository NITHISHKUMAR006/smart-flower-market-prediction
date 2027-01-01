from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.services.llm import explain


@pytest.mark.asyncio
async def test_explain_returns_none_when_provider_is_not_configured():
    settings = SimpleNamespace(llm_api_key="", llm_model="")

    assert await explain({}, [], settings) is None


@pytest.mark.asyncio
async def test_explain_returns_nonempty_message_content():
    settings = SimpleNamespace(
        llm_api_key="test-key",
        llm_model="test-model",
        llm_base_url="https://example.test/v1/",
        llm_timeout_seconds=5,
    )
    response = SimpleNamespace(
        json=lambda: {"choices": [{"message": {"content": "  Prices may rise.  "}}]},
        raise_for_status=lambda: None,
    )
    client = SimpleNamespace(post=AsyncMock(return_value=response))

    with patch("app.services.llm.httpx.AsyncClient") as client_type:
        client_type.return_value.__aenter__ = AsyncMock(return_value=client)
        client_type.return_value.__aexit__ = AsyncMock(return_value=None)
        result = await explain({"forecast": []}, [], settings)

    assert result == "Prices may rise."
    client.post.assert_awaited_once()


@pytest.mark.asyncio
async def test_explain_returns_none_when_provider_fails():
    settings = SimpleNamespace(
        llm_api_key="test-key",
        llm_model="test-model",
        llm_base_url="https://example.test/v1",
        llm_timeout_seconds=5,
    )

    with patch("app.services.llm.httpx.AsyncClient") as client_type:
        client_type.return_value.__aenter__ = AsyncMock(
            side_effect=httpx.ConnectError("connection failed")
        )
        result = await explain({}, [], settings)

    assert result is None
