import asyncio
import random
from datetime import datetime

class SupplierSimulator:
    def __init__(self, bus=None, items: list = None):
        self.bus = bus
        self.items = items or [
            {"id": "ITEM001", "quantity": 100, "location": "WarehouseA"},
            {"id": "ITEM002", "quantity": 50, "location": "WarehouseB"}
        ]
        self.running = False

    async def start(self):
        self.running = True
        while self.running:
            item = random.choice(self.items)
            delta = random.randint(-5, 5)
            item["quantity"] += delta
            event = {
                "item_id": item["id"],
                "quantity_delta": delta,
                "location": item["location"],
                "timestamp": datetime.utcnow().isoformat(),
                "source": "simulation"
            }
            if self.bus:
                await self.bus.publish("inventory.changed", event)
            await asyncio.sleep(3)

    def stop(self):
        self.running = False
