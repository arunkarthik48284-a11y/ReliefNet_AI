import random
import asyncio
from datetime import datetime

class VehicleSimulator:
    def __init__(self, bus=None, vehicle_ids: list = None):
        self.bus = bus
        self.vehicle_ids = vehicle_ids or ["V001", "V002", "V003"]
        self.positions = {vid: {"lat": 40.7128, "lng": -74.0060} for vid in self.vehicle_ids}
        self.running = False

    async def start(self):
        self.running = True
        while self.running:
            for vid in self.vehicle_ids:
                pos = self.positions[vid]
                pos["lat"] += random.uniform(-0.001, 0.001)
                pos["lng"] += random.uniform(-0.001, 0.001)
                ping = {
                    "vehicle_id": vid,
                    "lat": pos["lat"],
                    "lng": pos["lng"],
                    "speed": random.uniform(0, 80),
                    "heading": random.uniform(0, 360),
                    "timestamp": datetime.utcnow().isoformat(),
                    "source": "simulation"
                }
                if self.bus:
                    await self.bus.publish("vehicle.ping", ping)
            await asyncio.sleep(2)

    def stop(self):
        self.running = False
