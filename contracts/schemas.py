"""Single Python source of truth for MOSAIC-CONTRACT-v1.0."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import (
    FutureType,
    IncidentSeverity,
    IncidentType,
    OperationalPolicy,
    RecommendationStatus,
)

SchemaVersion = Literal["1.0"]
NonNegativeFloat = Annotated[float, Field(ge=0)]
NonNegativeInt = Annotated[int, Field(ge=0)]
Ratio = Annotated[float, Field(ge=0, le=1)]
PositiveFloat = Annotated[float, Field(gt=0)]


class ContractModel(BaseModel):
    """Strict base for contract objects and their nested values."""

    model_config = ConfigDict(extra="forbid")


class EdgeState(ContractModel):
    edge_id: str = Field(min_length=1)
    speed_mps: NonNegativeFloat
    vehicle_count: NonNegativeInt
    queue_length_vehicles: NonNegativeInt
    capacity_vehicles_per_hour: PositiveFloat
    occupancy_ratio: Ratio
    travel_time_sec: NonNegativeFloat


class JunctionState(ContractModel):
    junction_id: str = Field(min_length=1)
    pressure: Ratio
    signal_phase: str = Field(min_length=1)
    phase_remaining_sec: NonNegativeFloat
    max_wait_sec: NonNegativeFloat


class MobilityNetwork(ContractModel):
    edges: list[EdgeState] = Field(default_factory=list)
    junctions: list[JunctionState] = Field(default_factory=list)


class TransitVehicleState(ContractModel):
    vehicle_id: str = Field(min_length=1)
    route_id: str = Field(min_length=1)
    passenger_count_estimate: NonNegativeInt
    delay_sec: NonNegativeFloat


class MobilityState(ContractModel):
    """Observed mobility network state at a simulation timestamp."""

    schema_version: SchemaVersion
    timestamp_sec: NonNegativeFloat
    scenario_id: str = Field(min_length=1)
    network: MobilityNetwork
    transit: list[TransitVehicleState] = Field(default_factory=list)
    state_confidence: Ratio


class IncidentLocation(ContractModel):
    edge_id: str | None = Field(min_length=1)
    junction_id: str | None = Field(min_length=1)

    @model_validator(mode="after")
    def require_stable_location(self) -> "IncidentLocation":
        if self.edge_id is None and self.junction_id is None:
            raise ValueError("at least one of edge_id or junction_id is required")
        return self


class IncidentParameters(ContractModel):
    capacity_reduction_ratio: Ratio
    expected_duration_sec: NonNegativeFloat
    duration_uncertainty_sec: NonNegativeFloat
    lanes_blocked: NonNegativeInt | None
    gate_closure_eta_sec: NonNegativeFloat | None
    gate_reopen_eta_sec: NonNegativeFloat | None


class Incident(ContractModel):
    """A supplied mobility disruption and its explicit parameters."""

    schema_version: SchemaVersion
    incident_id: str = Field(min_length=1)
    scenario_id: str = Field(min_length=1)
    type: IncidentType
    severity: IncidentSeverity
    location: IncidentLocation
    start_time_sec: NonNegativeFloat
    parameters: IncidentParameters
    operational_policy: OperationalPolicy = OperationalPolicy.BALANCED


class SignalAction(ContractModel):
    junction_id: str = Field(min_length=1)
    phase: str = Field(min_length=1)
    delta_green_sec: NonNegativeFloat


class RouteGuidanceAction(ContractModel):
    from_edge: str = Field(min_length=1)
    alternate_route_id: str = Field(min_length=1)
    target_diversion_ratio: Ratio


class TransitPriorityAction(ContractModel):
    route_id: str = Field(min_length=1)
    enabled: bool


class CandidatePlan(ContractModel):
    """A fully specified intervention proposed by the AI engine."""

    schema_version: SchemaVersion
    plan_id: str = Field(min_length=1)
    incident_id: str = Field(min_length=1)
    intervention_level: int = Field(ge=0, le=5)
    signal_actions: list[SignalAction] = Field(default_factory=list)
    route_guidance: list[RouteGuidanceAction] = Field(default_factory=list)
    transit_priority: list[TransitPriorityAction] = Field(default_factory=list)


class PredictedMetrics(ContractModel):
    person_delay_sec: NonNegativeFloat
    avg_travel_time_sec: NonNegativeFloat
    avg_bus_delay_sec: NonNegativeFloat
    max_queue_vehicles: NonNegativeInt
    spillback_risk: Ratio
    max_link_utilization: Ratio


class InterventionSummary(ContractModel):
    reroute_ratio: Ratio
    signal_change_count: NonNegativeInt
    transit_priority_count: NonNegativeInt


class PlanEstimate(ContractModel):
    """Fast surrogate estimate; never equivalent to SUMO ground truth."""

    schema_version: SchemaVersion
    plan_id: str = Field(min_length=1)
    feasible: bool
    feasibility_reasons: list[str] = Field(default_factory=list)
    predicted: PredictedMetrics
    intervention: InterventionSummary
    surrogate_confidence: Ratio


class SimulationMetrics(ContractModel):
    total_person_delay_sec: NonNegativeFloat
    avg_travel_time_sec: NonNegativeFloat
    p95_travel_time_sec: NonNegativeFloat
    avg_bus_delay_sec: NonNegativeFloat
    max_queue_vehicles: NonNegativeInt
    spillback_events: NonNegativeInt
    network_throughput_vehicles: NonNegativeInt
    recovery_time_sec: NonNegativeFloat
    route_guidance_ratio: Ratio
    max_side_road_wait_sec: NonNegativeFloat
    max_link_utilization: Ratio


class SafetyConstraints(ContractModel):
    signal_safe: bool
    capacity_safe: bool
    max_wait_safe: bool
    transit_safe: bool


class SimulationResult(ContractModel):
    """Measured result from one SUMO counterfactual future."""

    schema_version: SchemaVersion
    simulation_id: str = Field(min_length=1)
    plan_id: str = Field(min_length=1)
    future_type: FutureType
    metrics: SimulationMetrics
    constraints: SafetyConstraints
    constraint_violations: list[str] = Field(default_factory=list)
    valid: bool


class RobustnessSummary(ContractModel):
    passed_scenarios: NonNegativeInt
    tested_scenarios: NonNegativeInt
    score: Ratio

    @model_validator(mode="after")
    def passed_cannot_exceed_tested(self) -> "RobustnessSummary":
        if self.passed_scenarios > self.tested_scenarios:
            raise ValueError("passed_scenarios cannot exceed tested_scenarios")
        return self


class ExpectedImprovement(ContractModel):
    person_delay_percent: float
    bus_delay_percent: float
    max_queue_percent: float


class RejectedPlan(ContractModel):
    plan_id: str = Field(min_length=1)
    reason: str = Field(min_length=1)


class Recommendation(ContractModel):
    """Final operator-facing decision after safety, policy, and robustness gates."""

    schema_version: SchemaVersion
    incident_id: str = Field(min_length=1)
    recommended_plan_id: str | None = Field(min_length=1)
    status: RecommendationStatus
    operational_policy: OperationalPolicy
    robustness: RobustnessSummary
    expected_improvement: ExpectedImprovement
    intervention: InterventionSummary
    pareto_frontier_plan_ids: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    rejected_plans: list[RejectedPlan] = Field(default_factory=list)

    @model_validator(mode="after")
    def recommendation_matches_status(self) -> "Recommendation":
        if self.status == RecommendationStatus.SAFE_TO_ACT and self.recommended_plan_id is None:
            raise ValueError("SAFE_TO_ACT requires recommended_plan_id")
        if self.status != RecommendationStatus.SAFE_TO_ACT and self.recommended_plan_id is not None:
            raise ValueError("non-SAFE_TO_ACT status requires recommended_plan_id to be null")
        return self
