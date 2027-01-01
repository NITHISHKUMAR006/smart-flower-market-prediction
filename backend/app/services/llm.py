"""Optional LLM explanation adapter; numeric forecasts remain model-owned."""

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)


async def explain(forecast: dict, evidence: list[dict], settings) -> str | None:
    """Explain supplied evidence when configured; never alter forecast values."""
    if not settings.llm_api_key or not settings.llm_model:
        return None

    prompt = (
        "Explain this forecast simply using only the supplied facts. "
        "Do not invent causes, sources, or numbers. Do not modify forecast values. "
        "State that historical similarity is context, not proof of causation.\n"
        f"FORECAST={forecast}\nHISTORICAL_EVIDENCE={evidence}"
    )
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={
                    "model": settings.llm_model,
                    "temperature": 0.2,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a cautious agricultural market analyst.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                },
            )
            response.raise_for_status()
            payload: Any = response.json()
            content = payload["choices"][0]["message"]["content"]
            return content.strip() if isinstance(content, str) and content.strip() else None
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        logger.exception("LLM explanation request failed")
        return None
