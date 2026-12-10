import math
from typing import Any
import httpx
from app.core.config import settings


def make_circle_polygon(lat: float, lng: float, radius_deg: float = 0.02, points: int = 16) -> dict[str, Any]:
    """Generate a GeoJSON Polygon approximating an irregular hazard zone around (lat, lng)."""
    coords: list[list[float]] = []
    for i in range(points):
        angle = 2 * math.pi * i / points
        # Slight organic perturbation so hazard zones look realistic rather than sterile circles
        wobble = 1.0 + 0.16 * math.sin(3 * angle) + 0.08 * math.cos(2 * angle)
        p_lng = round(lng + (radius_deg * 1.15) * wobble * math.cos(angle), 6)
        p_lat = round(lat + radius_deg * wobble * math.sin(angle), 6)
        coords.append([p_lng, p_lat])
    coords.append(coords[0])
    return {"type": "Polygon", "coordinates": [coords]}


async def fetch_live_weather(lat: float, lng: float) -> dict[str, Any]:
    """Fetch live weather baseline from Open-Meteo API with graceful fallback."""
    url = settings.OPEN_METEO_URL
    params = {
        "latitude": lat,
        "longitude": lng,
        "current": "temperature_2m,precipitation,rain,wind_speed_10m,weather_code",
        "timezone": "auto",
    }
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            current = data.get("current", {})
            return {
                "source": "open-meteo-live",
                "temperature_c": current.get("temperature_2m", 29.5),
                "precipitation_mm": current.get("precipitation", 0.0),
                "rain_mm": current.get("rain", 0.0),
                "wind_speed_kmh": current.get("wind_speed_10m", 14.0),
                "weather_code": current.get("weather_code", 3),
            }
    except Exception:
        return {
            "source": "simulated-sensor-fallback",
            "temperature_c": 27.8,
            "precipitation_mm": 12.4,
            "rain_mm": 12.4,
            "wind_speed_kmh": 28.0,
            "weather_code": 63,
        }


async def evaluate_region_weather(
    lat: float,
    lng: float,
    disaster_type: str = "FLOOD",
    is_simulated: bool = False,
) -> dict[str, Any]:
    """Combine live Open-Meteo baseline with simulated/active disaster telemetry."""
    baseline = await fetch_live_weather(lat, lng)

    if is_simulated or disaster_type in {"FLOOD", "CYCLONE"}:
        if disaster_type == "CYCLONE":
            rain_mm = max(baseline.get("rain_mm", 0.0), 96.5)
            wind_kmh = max(baseline.get("wind_speed_kmh", 0.0), 118.0)
            risk_score = 94
            advisory = "Severe cyclonic storm surge and downed power lines along coastal corridors."
        else:
            rain_mm = max(baseline.get("rain_mm", 0.0), 138.2)
            wind_kmh = max(baseline.get("wind_speed_kmh", 0.0), 54.0)
            risk_score = 91
            advisory = "Extreme flash-flood inundation (>1.4m) reported across low-lying arterial junctions."
    else:
        rain_mm = baseline.get("rain_mm", 0.0)
        wind_kmh = baseline.get("wind_speed_kmh", 15.0)
        risk_score = min(100, int(rain_mm * 1.2 + wind_kmh * 0.6))
        advisory = "Active regional weather monitoring."

    return {
        "baseline_source": baseline["source"],
        "temperature_c": baseline["temperature_c"],
        "rainfall_mm_hr": round(rain_mm, 1),
        "wind_speed_kmh": round(wind_kmh, 1),
        "risk_score": risk_score,
        "advisory": advisory,
    }
