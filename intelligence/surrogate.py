"""Fast deterministic impact surrogate and feasibility screen."""

from pathlib import Path

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate
from contracts.schemas import InterventionSummary, PredictedMetrics


def estimate_plan(state: MobilityState, incident: Incident, plan: CandidatePlan) -> PlanEstimate:
    total_vehicles = sum(edge.vehicle_count for edge in state.network.edges)
    base_travel = sum(edge.travel_time_sec * max(edge.vehicle_count, 1) for edge in state.network.edges)
    base_travel /= max(total_vehicles, 1)
    base_queue = max((edge.queue_length_vehicles for edge in state.network.edges), default=0)
    base_bus_delay = sum(vehicle.delay_sec for vehicle in state.transit) / max(len(state.transit), 1)
    reroute_ratio = sum(action.target_diversion_ratio for action in plan.route_guidance)
    signal_count = len(plan.signal_actions)
    transit_count = sum(action.enabled for action in plan.transit_priority)
    relief = min(0.55, signal_count * 0.06 + reroute_ratio * 0.9 + transit_count * 0.05)
    disruption = incident.parameters.capacity_reduction_ratio * 0.65
    max_utilization = max((edge.occupancy_ratio for edge in state.network.edges), default=0.0)
    projected_utilization = min(1.0, max_utilization + disruption * 0.3 - relief * 0.35)
    reasons: list[str] = []
    if any(action.delta_green_sec > 20 for action in plan.signal_actions):
        reasons.append("signal adjustment exceeds conservative 20-second bound")
    if reroute_ratio > 0.3:
        reasons.append("aggregate diversion exceeds conservative 30-percent bound")
    feasible = not reasons
    confidence = max(0.05, min(0.98, state.state_confidence - 0.08 - 0.02 * plan.intervention_level))
    return PlanEstimate(
        schema_version="1.0",
        plan_id=plan.plan_id,
        feasible=feasible,
        feasibility_reasons=reasons,
        predicted=PredictedMetrics(
            person_delay_sec=max(0.0, total_vehicles * base_travel * (1 + disruption - relief)),
            avg_travel_time_sec=max(0.0, base_travel * (1 + disruption - relief)),
            avg_bus_delay_sec=max(0.0, base_bus_delay * (1 + disruption - relief - transit_count * 0.18)),
            max_queue_vehicles=max(0, round(base_queue * (1 + disruption - relief))),
            spillback_risk=max(0.0, min(1.0, projected_utilization - 0.72)),
            max_link_utilization=projected_utilization,
        ),
        intervention=InterventionSummary(
            reroute_ratio=min(1.0, reroute_ratio),
            signal_change_count=signal_count,
            transit_priority_count=transit_count,
        ),
        surrogate_confidence=confidence,
    )


def estimate_plans(state: MobilityState, incident: Incident, plans: list[CandidatePlan]) -> list[PlanEstimate]:
    return [estimate_plan(state, incident, plan) for plan in plans]


def pareto_prune(estimates: list[PlanEstimate]) -> list[PlanEstimate]:
    """Keep feasible plans not dominated across delay, queue, risk, and intervention."""
    feasible = [estimate for estimate in estimates if estimate.feasible]

    def vector(item: PlanEstimate) -> tuple[float, ...]:
        return (
            item.predicted.person_delay_sec,
            item.predicted.avg_bus_delay_sec,
            float(item.predicted.max_queue_vehicles),
            item.predicted.spillback_risk,
            item.intervention.reroute_ratio,
            float(item.intervention.signal_change_count + item.intervention.transit_priority_count),
        )

    frontier: list[PlanEstimate] = []
    for item in feasible:
        current = vector(item)
        dominated = any(
            all(a <= b for a, b in zip(vector(other), current))
            and any(a < b for a, b in zip(vector(other), current))
            for other in feasible
            if other.plan_id != item.plan_id
        )
        if not dominated:
            frontier.append(item)
    return frontier


class XGBoostSurrogate:
    """Loaded SUMO-trained models with the same canonical output boundary."""

    targets = ("total_person_delay_sec", "avg_travel_time_sec", "avg_bus_delay_sec",
               "max_queue_vehicles", "max_link_utilization")

    def __init__(self, model_dir: Path):
        import joblib
        self.models = {target: joblib.load(model_dir / f"{target}.joblib") for target in self.targets}

    def __call__(self, state: MobilityState, incident: Incident,
                 plans: list[CandidatePlan]) -> list[PlanEstimate]:
        estimates = []
        for plan in plans:
            baseline = estimate_plan(state, incident, plan)
            edges = state.network.edges
            features = [[sum(edge.vehicle_count for edge in edges),
                sum(edge.queue_length_vehicles for edge in edges),
                sum(edge.occupancy_ratio for edge in edges) / max(len(edges), 1),
                incident.parameters.capacity_reduction_ratio,
                incident.parameters.expected_duration_sec, plan.intervention_level,
                len(plan.signal_actions), sum(a.target_diversion_ratio for a in plan.route_guidance),
                sum(a.enabled for a in plan.transit_priority), 42, 0]]
            predicted = {target: max(0.0, float(model.predict(features)[0]))
                         for target, model in self.models.items()}
            utilization = min(1.0, predicted["max_link_utilization"])
            estimates.append(baseline.model_copy(update={"predicted": PredictedMetrics(
                person_delay_sec=predicted["total_person_delay_sec"],
                avg_travel_time_sec=predicted["avg_travel_time_sec"],
                avg_bus_delay_sec=predicted["avg_bus_delay_sec"],
                max_queue_vehicles=round(predicted["max_queue_vehicles"]),
                spillback_risk=max(0.0, utilization - 0.72),
                max_link_utilization=utilization), "surrogate_confidence": 0.75}))
        return estimates
