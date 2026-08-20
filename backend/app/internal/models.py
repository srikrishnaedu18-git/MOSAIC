"""Typed internal models for process state, approval, and health."""

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class InternalModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class WorkflowState(str, Enum):
    IDLE = "IDLE"
    INCIDENT_ACTIVE = "INCIDENT_ACTIVE"
    ANALYZING = "ANALYZING"
    PLANS_READY = "PLANS_READY"
    SIMULATING = "SIMULATING"
    DECIDING = "DECIDING"
    RECOMMENDATION_READY = "RECOMMENDATION_READY"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    APPLYING = "APPLYING"
    MONITORING = "MONITORING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ApprovalDecision(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"


class ApprovalRecord(InternalModel):
    run_id: str
    recommended_plan_id: str
    decision: ApprovalDecision
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    operator_note: str | None = Field(default=None, max_length=500)
    shadow_mode: bool = True


class ModuleHealth(InternalModel):
    status: str
    mode: str
    detail: str | None = None


class WorkflowEvent(InternalModel):
    run_id: str | None
    state: WorkflowState
    message: str
    incident_id: str | None = None
    plan_id: str | None = None
    elapsed_sec: float | None = None


class ApprovalRequest(InternalModel):
    run_id: str
    plan_id: str
    operator_note: str | None = Field(default=None, max_length=500)


class RejectionRequest(InternalModel):
    run_id: str
    operator_note: str | None = Field(default=None, max_length=500)
