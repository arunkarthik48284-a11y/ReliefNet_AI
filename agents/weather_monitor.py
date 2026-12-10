from .base import BaseAgent

class WeatherMonitorAgent(BaseAgent):
    def __init__(self, agent_id: str = "weather_monitor", bus=None):
        super().__init__(agent_id, bus)

    async def start(self):
        await self.subscribe("weather.updated", self._handle_weather)
        await self.publish("agent.message", {
            "from": self.agent_id,
            "to": "system",
            "message_type": "status",
            "content": "WeatherMonitorAgent started"
        })

    async def _handle_weather(self, payload: dict):
        # Simple logic: if extreme weather, publish hazard alert
        severity = payload.get("severity", "low")
        if severity in ("high", "critical"):
            await self.publish("alert.created", {
                "title": "Weather Hazard",
                "severity": severity,
                "message": f"Severe weather: {payload.get('conditions', '')}",
                "affected_entities": [payload.get("vehicle_id")]
            })
        await self.audit("weather_processed", payload)
