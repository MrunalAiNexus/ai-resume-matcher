"""
Optional LLM integration layer. If AI_API_KEY is configured, this module
can be used to improve *phrasing* of suggestions/questions. It is never
used to compute the core match score (that must stay programmatic and
explainable), and it never fabricates facts about the candidate.

If no API key is present, callers should fall back to the deterministic
services (matching_engine, ats_analyzer, recommendation_engine,
interview_generator) directly — the app is fully functional without AI.
"""
from app.core.config import get_settings

settings = get_settings()


def ai_available() -> bool:
    return bool(settings.ai_api_key)


def polish_text(prompt: str, fallback: str) -> str:
    """
    Placeholder integration point for an LLM call. Kept deliberately
    minimal and isolated so a real provider (Anthropic, OpenAI, etc.) can
    be dropped in here without touching any other module. Returns the
    deterministic fallback text if no provider is configured or the call
    fails, so the app never breaks due to AI unavailability.
    """
    if not ai_available():
        return fallback

    try:
        import httpx

        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": settings.ai_api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": settings.ai_model,
                "max_tokens": 300,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=15.0,
        )
        response.raise_for_status()
        data = response.json()
        blocks = [b["text"] for b in data.get("content", []) if b.get("type") == "text"]
        return "\n".join(blocks).strip() or fallback
    except Exception:
        # Any failure (network, auth, rate limit) silently falls back —
        # the core app must keep working without the AI provider.
        return fallback
