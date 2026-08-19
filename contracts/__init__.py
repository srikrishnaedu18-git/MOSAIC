"""Canonical MOSAIC-CONTRACT-v1.0 Python contracts."""

from .enums import (
    FutureType,
    IncidentSeverity,
    IncidentType,
    OperationalPolicy,
    RecommendationStatus,
    WebSocketEventType,
)
from .schemas import (
    CandidatePlan,
    Incident,
    MobilityState,
    PlanEstimate,
    Recommendation,
    SimulationResult,
)

CONTRACT_VERSION = "MOSAIC-CONTRACT-v1.0"
SCHEMA_VERSION = "1.0"

__all__ = [
    "CONTRACT_VERSION",
    "SCHEMA_VERSION",
    "CandidatePlan",
    "FutureType",
    "Incident",
    "IncidentSeverity",
    "IncidentType",
    "MobilityState",
    "OperationalPolicy",
    "PlanEstimate",
    "Recommendation",
    "RecommendationStatus",
    "SimulationResult",
    "WebSocketEventType",
]
