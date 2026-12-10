from .base import BaseAgent

class SupplierInventoryAgent(BaseAgent):
    def __init__(self, agent_id: str = "supplier_inventory", bus=None):
        super().__init__(agent_id, bus)

    async def start(self):
        await self.publish("agent.message", {
            "from": self.agent_id,
            "to": "system",
            "message_type": "status",
            "content": "SupplierInventoryAgent started"
        })

    async def check_inventory(self, item_id: str):
        await self.publish("inventory.changed", {
            "item_id": item_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        await self.audit("inventory_checked", {"item_id": item_id})
