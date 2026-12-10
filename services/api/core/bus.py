# Message bus abstraction: InProcessBus and NATSBus behind common protocol
import asyncio
from typing import Callable, Dict, List, Any
from abc import ABC, abstractmethod

class MessageBus(ABC):
    @abstractmethod
    async def publish(self, topic: str, payload: Any) -> None:
        pass

    @abstractmethod
    async def subscribe(self, topic: str, handler: Callable[[Any], None]) -> None:
        pass

class InProcessBus(MessageBus):
    """In-memory pub/sub bus for dev/test."""
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._queue: asyncio.Queue = asyncio.Queue()
        self._running = False

    async def publish(self, topic: str, payload: Any) -> None:
        await self._queue.put((topic, payload))
        if not self._running:
            self._running = True
            asyncio.create_task(self._dispatch_loop())

    async def subscribe(self, topic: str, handler: Callable[[Any], None]) -> None:
        self._handlers.setdefault(topic, []).append(handler)

    async def _dispatch_loop(self):
        while self._running:
            try:
                topic, payload = await asyncio.wait_for(self._queue.get(), timeout=0.5)
                for handler in self._handlers.get(topic, []):
                    try:
                        if asyncio.iscoroutinefunction(handler):
                            await handler(payload)
                        else:
                            handler(payload)
                    except Exception:
                        pass
            except asyncio.TimeoutError:
                continue

class NATSBus(MessageBus):
    """NATS implementation stub."""
    def __init__(self, url: str = "nats://localhost:4222"):
        self.url = url
        self._nc = None

    async def publish(self, topic: str, payload: Any) -> None:
        # Stub: connect and publish when NATS is available
        pass

    async def subscribe(self, topic: str, handler: Callable[[Any], None]) -> None:
        # Stub: subscribe when NATS is available
        pass
