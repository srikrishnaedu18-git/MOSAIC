"""Transport-only event envelope; payloads remain canonical domain objects."""

from typing import Any

from pydantic import BaseModel, ConfigDict

from contracts import WebSocketEventType


class WebSocketEventEnvelope(BaseModel):
    """Carries one canonical object over WebSocket without redefining it."""

    model_config = ConfigDict(extra="forbid")

    event_type: WebSocketEventType
    payload: dict[str, Any]
