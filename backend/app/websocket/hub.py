"""In-process WebSocket fan-out for canonical MOSAIC domain events."""

import asyncio
from collections.abc import Iterable

from fastapi import WebSocket
from pydantic import BaseModel

from contracts import WebSocketEventType


class EventHub:
    """Broadcasts canonical objects; no domain state or business logic lives here."""

    def __init__(self) -> None:
        self._clients: list[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._clients.append(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            if websocket in self._clients:
                self._clients.remove(websocket)

    async def publish(self, event_type: WebSocketEventType, payload: BaseModel) -> None:
        message = {"event_type": event_type.value, "payload": payload.model_dump(mode="json")}
        stale: list[WebSocket] = []
        for client in tuple(self._clients):
            try:
                await client.send_json(message)
            except RuntimeError:
                stale.append(client)
        await self.remove_many(stale)

    async def remove_many(self, clients: Iterable[WebSocket]) -> None:
        async with self._lock:
            self._clients = [client for client in self._clients if client not in clients]


event_hub = EventHub()
