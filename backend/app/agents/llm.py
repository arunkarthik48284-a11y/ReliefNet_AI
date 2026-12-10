import asyncio
from typing import Any
from app.core.config import settings


async def generate_agent_reasoning(
    agent_name: str,
    context_summary: str,
    fallback_text: str,
) -> str:
    """Use Gemini API for concise operational reasoning, with deterministic fallback."""
    if not settings.GEMINI_API_KEY:
        return fallback_text

    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        prompt = (
            f"You are {agent_name} inside ReliefNet AI, an autonomous emergency supply chain command center.\n"
            f"Given the verified tool telemetry below, write a crisp 1-2 sentence operational decision rationale "
            f"citing exact numbers and entity names. Never invent numbers.\n\n"
            f"Telemetry:\n{context_summary}"
        )

        def _call() -> str:
            resp = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )
            return (resp.text or "").strip()

        result = await asyncio.wait_for(asyncio.to_thread(_call), timeout=7.0)
        return result or fallback_text
    except Exception:
        return fallback_text


def synthesize_coordination_summary(state: dict[str, Any]) -> str:
    """Build deterministic high-precision operational rationale if Gemini is offline."""
    weather = state.get("weather_assessment") or {}
    inv_matches = state.get("inventory_matches") or []
    routes = state.get("route_plans") or []
    shelter = state.get("shelter_context") or {}

    supplier_names = ", ".join(m["supplier_name"] for m in inv_matches) or "Regional Depot"
    total_dist = sum(r.get("distance_km", 0.0) for r in routes)
    avoided_cnt = sum(len(r.get("avoided_zone_ids", [])) for r in routes)
    detour_km = round(sum(r.get("detour_km", 0.0) for r in routes), 2)

    return (
        f"Coordinated dispatch to {shelter.get('name', 'Shelter')} from {supplier_names}. "
        f"Weather risk {weather.get('risk_score', 85)}/100 ({weather.get('rainfall_mm_hr', 0)} mm/h). "
        f"Computed safe route ({total_dist:.1f} km, +{detour_km:.1f} km bypass avoiding {avoided_cnt} hazard zone(s))."
    )
