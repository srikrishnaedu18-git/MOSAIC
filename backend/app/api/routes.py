"""Minimal endpoints proving canonical contract integration."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

from contracts import (
    CONTRACT_VERSION, SCHEMA_VERSION, CandidatePlan, Incident, MobilityState,
    PlanEstimate, Recommendation, SimulationResult, WebSocketEventType,
)
from backend.app.services.orchestration import orchestrator
from backend.app.websocket.hub import event_hub

router = APIRouter(prefix="/api/v1")


@router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/contracts/version", tags=["contracts"])
async def contract_version() -> dict[str, str]:
    return {"contract_version": CONTRACT_VERSION, "schema_version": SCHEMA_VERSION}


@router.post("/contracts/validate/incident", response_model=Incident, tags=["contracts"])
async def validate_incident(incident: Incident) -> Incident:
    return incident


@router.post(
    "/contracts/validate/candidate-plan",
    response_model=CandidatePlan,
    tags=["contracts"],
)
async def validate_candidate_plan(plan: CandidatePlan) -> CandidatePlan:
    return plan


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidates: list[CandidatePlan]
    estimates: list[PlanEstimate]
    finalists: list[CandidatePlan]


@router.post("/incidents", response_model=Incident, tags=["orchestration"])
async def set_incident(incident: Incident) -> Incident:
    result = orchestrator.set_incident(incident)
    await event_hub.publish(WebSocketEventType.INCIDENT, result)
    return result


@router.post("/mobility-state", response_model=MobilityState, tags=["orchestration"])
async def set_mobility_state(state: MobilityState) -> MobilityState:
    try:
        result = orchestrator.set_mobility(state)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await event_hub.publish(WebSocketEventType.MOBILITY_STATE, result)
    return result


@router.post("/analysis", response_model=AnalysisResponse, tags=["orchestration"])
async def run_analysis() -> AnalysisResponse:
    try:
        candidates, estimates, finalists = orchestrator.analyze()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    for item in candidates:
        await event_hub.publish(WebSocketEventType.CANDIDATE_PLAN, item)
    for item in estimates:
        await event_hub.publish(WebSocketEventType.PLAN_ESTIMATE, item)
    return AnalysisResponse(candidates=candidates, estimates=estimates, finalists=finalists)


@router.post("/simulation-results", response_model=Recommendation, tags=["orchestration"])
async def submit_simulation_results(results: list[SimulationResult]) -> Recommendation:
    try:
        recommendation = orchestrator.decide(results)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    for result in results:
        await event_hub.publish(WebSocketEventType.SIMULATION_RESULT, result)
    await event_hub.publish(WebSocketEventType.RECOMMENDATION, recommendation)
    return recommendation


@router.post("/reset", tags=["orchestration"])
async def reset() -> dict[str, str]:
    orchestrator.reset()
    return {"status": "reset"}
