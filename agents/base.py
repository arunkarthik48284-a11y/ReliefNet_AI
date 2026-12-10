import asyncio
from typing import Dict, Any, Optional, Callable
from datetime import datetime
from uuid import uuid4

class BaseAgent:
    def __init__(self, agent_id: Optional[str] = None, bus=None):
        self.agent_id = agent_id or uuid4().hex
        self.bus = bus
        self.subscriptions: Dict[str, Callable] = {}
        self.running = False
        self.tools: Dict[str, Any] = {}

    async def subscribe(self, topic: str, handler: Callable):
        self.subscriptions[topic] = handler
        if self.bus:
            await self.bus.subscribe(topic, handler)

    async def publish(self, topic: str, payload: Any):
        if self.bus:
            await self.bus.publish(topic, payload)
        else:
            # In-process dispatch
            if topic in self.subscriptions:
                await self.subscriptions[topic](payload)

    async def audit(self, event_type: str, details: Optional[Dict] = None):
        print(f"[AUDIT] agent={self.agent_id} event={event_type} details={details}")

    async def run(self):
        self.running = True
        while self.running:
            await asyncio.sleep(0.1)

    def stop(self):
        self.running = False
