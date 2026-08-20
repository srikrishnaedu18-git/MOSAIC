"""Async-safe in-memory state for one hackathon control-room session."""

import asyncio
from dataclasses import dataclass, field

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult
from backend.app.internal.models import AnalysisContext, ApprovalRecord, WorkflowState


@dataclass
class SessionData:
    mobility_state: MobilityState | None = None
    incident: Incident | None = None
    candidates: list[CandidatePlan] = field(default_factory=list)
    estimates: list[PlanEstimate] = field(default_factory=list)
    finalists: list[CandidatePlan] = field(default_factory=list)
    simulation_results: list[SimulationResult] = field(default_factory=list)
    recommendation: Recommendation | None = None
    workflow_state: WorkflowState = WorkflowState.IDLE
    scenario_id: str | None = None
    run_id: str | None = None
    approval: ApprovalRecord | None = None
    error: str | None = None
    timings_sec: dict[str, float] = field(default_factory=dict)
    analysis_context: AnalysisContext | None = None


class StateStore:
    def __init__(self) -> None:
        self._data = SessionData()
        self._lock = asyncio.Lock()
        self.generation = 0

    async def reset(self) -> int:
        async with self._lock:
            self.generation += 1
            self._data = SessionData()
            return self.generation

    async def snapshot(self) -> SessionData:
        async with self._lock:
            data = self._data
            return SessionData(
                mobility_state=data.mobility_state, incident=data.incident,
                candidates=list(data.candidates), estimates=list(data.estimates),
                finalists=list(data.finalists), simulation_results=list(data.simulation_results),
                recommendation=data.recommendation, workflow_state=data.workflow_state,
                scenario_id=data.scenario_id, run_id=data.run_id, approval=data.approval,
                error=data.error, timings_sec=dict(data.timings_sec),
                analysis_context=data.analysis_context,
            )

    async def mutate(self, **changes) -> SessionData:
        async with self._lock:
            for name, value in changes.items():
                if not hasattr(self._data, name):
                    raise AttributeError(name)
                setattr(self._data, name, value)
            return self._data

    async def start_incident(self, incident: Incident) -> None:
        async with self._lock:
            self.generation += 1
            self._data = SessionData(
                incident=incident,
                workflow_state=WorkflowState.INCIDENT_ACTIVE,
                scenario_id=incident.scenario_id,
            )


state_store = StateStore()
