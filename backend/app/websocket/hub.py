"""In-process WebSocket fan-out for canonical MOSAIC domain events."""

import asyncio
from collections.abc import Iterable, Mapping
from typing import Any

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

    @property
    def connection_count(self) -> int:
        return len(self._clients)

    def envelope(self, event_type: WebSocketEventType | str, payload: BaseModel | Mapping[str, Any]) -> dict[str, Any]:
        name = event_type.value if isinstance(event_type, WebSocketEventType) else event_type
        body = payload.model_dump(mode="json") if isinstance(payload, BaseModel) else dict(payload)
        return {"event_type": name, "payload": body}

    async def send_to(self, client: WebSocket, event_type: WebSocketEventType | str, payload: BaseModel | Mapping[str, Any]) -> None:
        await client.send_json(self.envelope(event_type, payload))

    async def publish(self, event_type: WebSocketEventType | str, payload: BaseModel | Mapping[str, Any]) -> None:
        message = self.envelope(event_type, payload)
        stale: list[WebSocket] = []
        for client in tuple(self._clients):
            try:
                await client.send_json(message)
            except Exception:
                stale.append(client)
        await self.remove_many(stale)

    async def remove_many(self, clients: Iterable[WebSocket]) -> None:
        async with self._lock:
            self._clients = [client for client in self._clients if client not in clients]


event_hub = EventHub()
