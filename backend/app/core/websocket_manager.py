import asyncio
import json
from typing import Any
from fastapi import WebSocket


class ConnectionManager:
    """Manages active WebSocket connections and broadcasts real-time events."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(self, event_type: str, data: Any) -> None:
        """Broadcast a typed JSON event to all connected dashboard clients."""
        payload = json.dumps({"type": event_type, "data": data}, default=str)
        async with self._lock:
            targets = list(self._connections)

        dead: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)

        if dead:
            async with self._lock:
                for ws in dead:
                    self._connections.discard(ws)


ws_manager = ConnectionManager()
