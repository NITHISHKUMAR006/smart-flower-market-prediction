"""LLM only explains the forecast; it never calculates or changes prices."""
import httpx
async def explain(forecast, evidence, settings):
    if not settings.llm_api_key or not settings.llm_model: return None
    prompt = ("Explain this forecast simply. Use only supplied facts. Do not invent causes or alter numbers. "
              "Say historical similarity is context, not proof of causation.\n"
              f"FORECAST={forecast}\nHISTORICAL_EVIDENCE={evidence}")
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(settings.llm_base_url.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={"model": settings.llm_model, "temperature": 0.2,
                  "messages": [{"role": "system", "content": "You are a cautious agricultural market analyst."},
                               {"role": "user", "content": prompt}]})
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
