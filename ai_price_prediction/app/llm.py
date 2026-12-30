"""Optional grounded explanation using an OpenAI-compatible chat endpoint."""
from __future__ import annotations

import os
import httpx


async def explain_forecast(forecast: dict, evidence: list[dict]) -> str | None:
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    if not api_key or not model:
        return None

    prompt = (
        "Explain this flower-price forecast for a market user in simple language. "
        "Use only the supplied forecast and evidence. Do not invent causes, weather, "
        "festival effects, or market facts. Clearly say evidence is historical context, "
        "not proof of causation. Mention the unit and validation MAE. If evidence is "
        "sparse, say so. Never change the numeric forecast.\n\n"
        f"FORECAST JSON: {forecast}\n"
        f"RETRIEVED HISTORICAL EVIDENCE: {evidence}"
    )
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "You are a cautious agricultural market analyst."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
            },
        )
        response.raise_for_status()
        payload = response.json()
    return payload["choices"][0]["message"]["content"]
