"""Explicit legal transitions for the backend-only workflow state."""

from backend.app.internal.models import WorkflowState

ALLOWED: dict[WorkflowState, set[WorkflowState]] = {
    WorkflowState.IDLE: {WorkflowState.INCIDENT_ACTIVE},
    WorkflowState.INCIDENT_ACTIVE: {WorkflowState.ANALYZING, WorkflowState.IDLE},
    WorkflowState.ANALYZING: {WorkflowState.PLANS_READY, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.PLANS_READY: {WorkflowState.SIMULATING, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.SIMULATING: {WorkflowState.DECIDING, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.DECIDING: {WorkflowState.RECOMMENDATION_READY, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.RECOMMENDATION_READY: {WorkflowState.AWAITING_APPROVAL, WorkflowState.COMPLETED, WorkflowState.IDLE},
    WorkflowState.AWAITING_APPROVAL: {WorkflowState.APPROVED, WorkflowState.COMPLETED, WorkflowState.IDLE},
    WorkflowState.APPROVED: {WorkflowState.APPLYING, WorkflowState.COMPLETED, WorkflowState.IDLE},
    WorkflowState.APPLYING: {WorkflowState.MONITORING, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.MONITORING: {WorkflowState.COMPLETED, WorkflowState.FAILED, WorkflowState.IDLE},
    WorkflowState.COMPLETED: {WorkflowState.INCIDENT_ACTIVE, WorkflowState.IDLE},
    WorkflowState.FAILED: {WorkflowState.INCIDENT_ACTIVE, WorkflowState.IDLE},
}


def ensure_transition(current: WorkflowState, target: WorkflowState) -> None:
    if target not in ALLOWED.get(current, set()):
        raise ValueError(f"invalid workflow transition: {current.value} -> {target.value}")
