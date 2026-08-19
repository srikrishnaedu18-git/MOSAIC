"""Frozen enumerations shared by every MOSAIC module."""

from enum import Enum


class StringEnum(str, Enum):
    """JSON-friendly enum base."""


class IncidentType(StringEnum):
    RAILWAY_CLOSURE = "RAILWAY_CLOSURE"
    ACCIDENT = "ACCIDENT"
    ROAD_CLOSURE = "ROAD_CLOSURE"
    DEMAND_SURGE = "DEMAND_SURGE"
    WEATHER = "WEATHER"
    EMERGENCY = "EMERGENCY"


class IncidentSeverity(StringEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class FutureType(StringEnum):
    EXPECTED = "EXPECTED"
    STRESS = "STRESS"
    LOW_COMPLIANCE = "LOW_COMPLIANCE"


class RecommendationStatus(StringEnum):
    SAFE_TO_ACT = "SAFE_TO_ACT"
    REJECTED = "REJECTED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    INSUFFICIENT_CONFIDENCE = "INSUFFICIENT_CONFIDENCE"


class OperationalPolicy(StringEnum):
    BALANCED = "BALANCED"
    TRANSIT_PRIORITY = "TRANSIT_PRIORITY"
    EMERGENCY = "EMERGENCY"


class WebSocketEventType(StringEnum):
    MOBILITY_STATE = "MOBILITY_STATE"
    INCIDENT = "INCIDENT"
    CANDIDATE_PLAN = "CANDIDATE_PLAN"
    PLAN_ESTIMATE = "PLAN_ESTIMATE"
    SIMULATION_RESULT = "SIMULATION_RESULT"
    RECOMMENDATION = "RECOMMENDATION"
