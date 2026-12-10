import random
import asyncio
from datetime import datetime

class WeatherSimulator:
    def __init__(self, bus=None, locations: list = None):
        self.bus = bus
        self.locations = locations or ["CityCenter", "Airport", "Downtown"]
        self.running = False

    async def start(self):
        self.running = True
        while self.running:
            reading = {
                "location": random.choice(self.locations),
                "temperature": random.uniform(10, 35),
                "humidity": random.uniform(30, 90),
                "pressure": random.uniform(1000, 1020),
                "conditions": random.choice(["clear", "cloudy", "rain", "fog"]),
                "timestamp": datetime.utcnow().isoformat(),
                "source": "simulation"
            }
            if self.bus:
                await self.bus.publish("weather.updated", reading)
            await asyncio.sleep(5)

    def stop(self):
        self.running = False
