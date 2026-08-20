"""Typed domain-event helpers and configurable mobility-state throttling."""

import asyncio
import time

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult, WebSocketEventType
from backend.app.config import settings
from .hub import EventHub, event_hub


class EventPublisher:
    def __init__(self, hub: EventHub = event_hub, mobility_interval_sec: float = settings.mobility_broadcast_interval_sec) -> None:
        self.hub, self.mobility_interval_sec = hub, mobility_interval_sec
        self._last_mobility_at = 0.0
        self._lock = asyncio.Lock()

    async def mobility(self, value: MobilityState, force: bool = False) -> bool:
        async with self._lock:
            now = time.monotonic()
            if not force and now - self._last_mobility_at < self.mobility_interval_sec:
                return False
            self._last_mobility_at = now
        await self.hub.publish(WebSocketEventType.MOBILITY_STATE, value); return True

    async def incident(self, value: Incident) -> None: await self.hub.publish(WebSocketEventType.INCIDENT, value)
    async def candidate(self, value: CandidatePlan) -> None: await self.hub.publish(WebSocketEventType.CANDIDATE_PLAN, value)
    async def estimate(self, value: PlanEstimate) -> None: await self.hub.publish(WebSocketEventType.PLAN_ESTIMATE, value)
    async def simulation_result(self, value: SimulationResult) -> None: await self.hub.publish(WebSocketEventType.SIMULATION_RESULT, value)
    async def recommendation(self, value: Recommendation) -> None: await self.hub.publish(WebSocketEventType.RECOMMENDATION, value)


event_publisher = EventPublisher()
