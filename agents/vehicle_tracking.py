from .base import BaseAgent

class VehicleTrackingAgent(BaseAgent):
    def __init__(self, agent_id: str = "vehicle_tracking", bus=None):
        super().__init__(agent_id, bus)

    async def start(self):
        await self.publish("agent.message", {
            "from": self.agent_id,
            "to": "system",
            "message_type": "status",
            "content": "VehicleTrackingAgent started"
        })

    async def track_vehicle(self, vehicle_id: str, lat: float, lng: float):
        await self.publish("vehicle.ping", {
            "vehicle_id": vehicle_id,
            "lat": lat,
            "lng": lng,
            "timestamp": datetime.utcnow().isoformat()
        })
        await self.audit("vehicle_tracked", {"vehicle_id": vehicle_id, "lat": lat, "lng": lng})
