"""Minimal endpoints proving canonical contract integration."""

from fastapi import APIRouter

from contracts import CONTRACT_VERSION, SCHEMA_VERSION, CandidatePlan, Incident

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
