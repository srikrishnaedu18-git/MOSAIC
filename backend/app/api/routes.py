"""Typed REST surface for state, scenarios, workflow, and human control."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

from contracts import (
    CONTRACT_VERSION, SCHEMA_VERSION, CandidatePlan, Incident, MobilityState,
    PlanEstimate, Recommendation, SimulationResult, WebSocketEventType,
)
from backend.app.config import settings
from backend.app.internal.models import AnalysisContext, ApprovalRecord, ApprovalRequest, ModuleHealth, RejectionRequest, WorkflowState
from backend.app.orchestration.engine import workflow_engine
from backend.app.services.state_store import state_store
from backend.app.websocket.hub import event_hub
from backend.app.websocket.publisher import event_publisher

router = APIRouter(prefix="/api/v1")


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AnalysisResponse(ApiModel):
    candidates: list[CandidatePlan]
    estimates: list[PlanEstimate]
    finalists: list[CandidatePlan]


class StartResponse(ApiModel):
    run_id: str
    workflow_state: WorkflowState


class StateResponse(ApiModel):
    mobility_state: MobilityState | None
    incident: Incident | None
    candidates: list[CandidatePlan]
    estimates: list[PlanEstimate]
    finalists: list[CandidatePlan]
    simulation_results: list[SimulationResult]
    recommendation: Recommendation | None
    workflow_state: WorkflowState
    scenario_id: str | None
    run_id: str | None
    approval: ApprovalRecord | None
    error: str | None
    timings_sec: dict[str, float]
    analysis_context: AnalysisContext | None


def state_response(snapshot) -> StateResponse:
    return StateResponse(**snapshot.__dict__)


@router.get("/health", tags=["system"])
async def health() -> dict[str, str]: return {"status": "ok"}


@router.get("/health/doctor", tags=["system"])
async def doctor() -> dict[str, ModuleHealth]:
    simulation_status, simulation_detail = workflow_engine.simulation.health()
    intelligence_status, intelligence_detail = workflow_engine.intelligence.health()
    return {
        "contracts": ModuleHealth(status="OK", mode=CONTRACT_VERSION),
        "backend": ModuleHealth(status="OK", mode=settings.mode.upper()),
        "simulation": ModuleHealth(status=simulation_status, mode=workflow_engine.simulation.mode, detail=simulation_detail),
        "intelligence": ModuleHealth(status=intelligence_status, mode=workflow_engine.intelligence.mode, detail=intelligence_detail),
        "websocket": ModuleHealth(status="OK", mode="IN_PROCESS", detail=f"{event_hub.connection_count} clients"),
        "frontend": ModuleHealth(status="READY", mode="REST+WEBSOCKET"),
    }


@router.get("/contracts/version", tags=["contracts"])
async def contract_version() -> dict[str, str]: return {"contract_version": CONTRACT_VERSION, "schema_version": SCHEMA_VERSION}


@router.post("/contracts/validate/incident", response_model=Incident, tags=["contracts"])
async def validate_incident(incident: Incident) -> Incident: return incident


@router.post("/contracts/validate/candidate-plan", response_model=CandidatePlan, tags=["contracts"])
async def validate_candidate_plan(plan: CandidatePlan) -> CandidatePlan: return plan


@router.get("/state", response_model=StateResponse, tags=["state"])
async def get_state() -> StateResponse: return state_response(await state_store.snapshot())


@router.post("/scenarios/incident", response_model=Incident, tags=["scenarios"])
@router.post("/incidents", response_model=Incident, include_in_schema=False)
async def create_incident(incident: Incident) -> Incident:
    return await workflow_engine.create_incident(incident)


@router.post("/mobility-state", response_model=MobilityState, tags=["integration"])
async def ingest_mobility_state(mobility: MobilityState) -> MobilityState:
    snapshot = await state_store.snapshot()
    if snapshot.incident and snapshot.incident.scenario_id != mobility.scenario_id:
        raise HTTPException(status_code=409, detail="MobilityState and Incident scenario_id must match")
    await state_store.mutate(mobility_state=mobility)
    await event_publisher.mobility(mobility)
    return mobility


@router.post("/analysis/start", response_model=StartResponse, status_code=202, tags=["analysis"])
async def start_analysis() -> StartResponse:
    try: run_id = await workflow_engine.start()
    except (ValueError, RuntimeError) as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
    return StartResponse(run_id=run_id, workflow_state=WorkflowState.ANALYZING)


@router.get("/analysis/status", response_model=StateResponse, tags=["analysis"])
async def analysis_status() -> StateResponse: return state_response(await state_store.snapshot())


@router.post("/analysis", response_model=AnalysisResponse, tags=["analysis"], include_in_schema=False)
async def legacy_run_analysis() -> AnalysisResponse:
    try:
        await workflow_engine.start(); await workflow_engine.wait()
    except (ValueError, RuntimeError) as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
    snapshot = await state_store.snapshot()
    if snapshot.workflow_state == WorkflowState.FAILED:
        raise HTTPException(status_code=503, detail=snapshot.error or "analysis failed")
    return AnalysisResponse(candidates=snapshot.candidates, estimates=snapshot.estimates, finalists=snapshot.finalists)


@router.post("/simulation-results", response_model=Recommendation, tags=["integration"])
async def ingest_simulation_results(results: list[SimulationResult]) -> Recommendation:
    snapshot = await state_store.snapshot()
    if not snapshot.incident or not snapshot.mobility_state:
        raise HTTPException(status_code=409, detail="Incident and MobilityState are required")
    try: recommendation = await workflow_engine.intelligence.recommend(snapshot.mobility_state, snapshot.incident, results)
    except Exception as exc: raise HTTPException(status_code=502, detail=f"Intelligence adapter failed: {type(exc).__name__}") from exc
    await state_store.mutate(simulation_results=results, recommendation=recommendation, workflow_state=WorkflowState.AWAITING_APPROVAL if recommendation.recommended_plan_id else WorkflowState.COMPLETED)
    for result in results: await event_hub.publish(WebSocketEventType.SIMULATION_RESULT, result)
    await event_hub.publish(WebSocketEventType.RECOMMENDATION, recommendation)
    return recommendation


@router.get("/recommendation", response_model=Recommendation | None, tags=["recommendation"])
async def recommendation() -> Recommendation | None:
    return (await state_store.snapshot()).recommendation


@router.post("/control/approve", response_model=ApprovalRecord, tags=["control"])
async def approve(request: ApprovalRequest) -> ApprovalRecord:
    try: return await workflow_engine.approve(request.run_id, request.plan_id, request.operator_note)
    except ValueError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/control/reject", response_model=ApprovalRecord, tags=["control"])
async def reject(request: RejectionRequest) -> ApprovalRecord:
    try: return await workflow_engine.reject(request.run_id, request.operator_note)
    except ValueError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/scenarios/reset", tags=["scenarios"])
@router.post("/reset", include_in_schema=False)
async def reset() -> dict[str, str]:
    await workflow_engine.cancel_and_reset()
    return {"status": "reset"}
