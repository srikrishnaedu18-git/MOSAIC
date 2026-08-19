"""Robust safety, policy, Pareto, and minimum-intervention decision gates."""

from dataclasses import dataclass

from contracts import (
    CandidatePlan,
    FutureType,
    Incident,
    OperationalPolicy,
    PlanEstimate,
    Recommendation,
    RecommendationStatus,
    SimulationResult,
)
from contracts.schemas import ExpectedImprovement, InterventionSummary, RejectedPlan, RobustnessSummary


@dataclass(frozen=True)
class DecisionConfig:
    required_future_types: tuple[FutureType, ...] = (
        FutureType.EXPECTED,
        FutureType.STRESS,
        FutureType.LOW_COMPLIANCE,
    )
    minimum_robustness: float = 1.0
    minimum_surrogate_confidence: float = 0.55
    max_balanced_reroute_ratio: float = 0.25


def _safe(result: SimulationResult) -> bool:
    constraints = result.constraints
    return result.valid and not result.constraint_violations and all(
        (constraints.signal_safe, constraints.capacity_safe, constraints.max_wait_safe, constraints.transit_safe)
    )


def _policy_ok(policy: OperationalPolicy, result: SimulationResult, plan: CandidatePlan, config: DecisionConfig) -> bool:
    if policy == OperationalPolicy.BALANCED:
        return result.metrics.route_guidance_ratio <= config.max_balanced_reroute_ratio
    if policy == OperationalPolicy.TRANSIT_PRIORITY:
        return bool(plan.transit_priority) and result.constraints.transit_safe
    return result.constraints.signal_safe and result.constraints.capacity_safe


def _objective_vector(
    result: SimulationResult, plan: CandidatePlan, estimate: PlanEstimate
) -> tuple[float, ...]:
    return (
        result.metrics.total_person_delay_sec,
        result.metrics.avg_bus_delay_sec,
        float(result.metrics.max_queue_vehicles),
        float(result.metrics.spillback_events),
        result.metrics.recovery_time_sec,
        float(plan.intervention_level),
        estimate.intervention.reroute_ratio,
        float(estimate.intervention.signal_change_count + estimate.intervention.transit_priority_count),
    )


def recommend(
    incident: Incident,
    plans: list[CandidatePlan],
    estimates: list[PlanEstimate],
    results: list[SimulationResult],
    config: DecisionConfig = DecisionConfig(),
) -> Recommendation:
    """Apply locked gates and emit a canonical operator-facing recommendation."""
    plan_by_id = {plan.plan_id: plan for plan in plans}
    estimate_by_id = {estimate.plan_id: estimate for estimate in estimates}
    grouped: dict[str, list[SimulationResult]] = {}
    for result in results:
        if result.plan_id in plan_by_id:
            grouped.setdefault(result.plan_id, []).append(result)

    rejected: list[RejectedPlan] = []
    eligible: dict[str, list[SimulationResult]] = {}
    scores: dict[str, float] = {}
    for plan in plans:
        estimate = estimate_by_id.get(plan.plan_id)
        plan_results = grouped.get(plan.plan_id, [])
        if estimate is None or not estimate.feasible:
            rejected.append(RejectedPlan(plan_id=plan.plan_id, reason="Failed fast feasibility gate"))
            continue
        if estimate.surrogate_confidence < config.minimum_surrogate_confidence:
            rejected.append(RejectedPlan(plan_id=plan.plan_id, reason="Insufficient surrogate confidence"))
            continue
        results_by_future = {result.future_type: result for result in plan_results}
        if not set(config.required_future_types).issubset(results_by_future):
            rejected.append(RejectedPlan(plan_id=plan.plan_id, reason="Missing required uncertainty simulations"))
            continue
        required_results = [results_by_future[future] for future in config.required_future_types]
        if not all(_safe(result) for result in required_results):
            rejected.append(RejectedPlan(plan_id=plan.plan_id, reason="Failed hard safety gate"))
            continue
        passed = [
            result for result in required_results
            if _policy_ok(incident.operational_policy, result, plan, config)
        ]
        score = len(passed) / len(required_results)
        scores[plan.plan_id] = score
        if score < config.minimum_robustness:
            rejected.append(RejectedPlan(plan_id=plan.plan_id, reason="Failed safety, policy, or robustness gate"))
            continue
        eligible[plan.plan_id] = required_results

    if not eligible:
        confidence_failure = any("confidence" in item.reason.lower() for item in rejected)
        status = RecommendationStatus.INSUFFICIENT_CONFIDENCE if confidence_failure and not results else RecommendationStatus.NEEDS_REVIEW
        return _empty_recommendation(incident, status, rejected)

    representative = {
        plan_id: max(items, key=lambda r: r.metrics.total_person_delay_sec)
        for plan_id, items in eligible.items()
    }
    vectors = {
        plan_id: _objective_vector(result, plan_by_id[plan_id], estimate_by_id[plan_id])
        for plan_id, result in representative.items()
    }
    frontier = []
    for plan_id, current in vectors.items():
        dominated = any(
            all(a <= b for a, b in zip(other, current))
            and any(a < b for a, b in zip(other, current))
            for other_id, other in vectors.items()
            if other_id != plan_id
        )
        if not dominated:
            frontier.append(plan_id)
    # Minimum Robust Intervention: lexicographic, deliberately not a weighted score.
    selected_id = min(
        frontier,
        key=lambda plan_id: (
            plan_by_id[plan_id].intervention_level,
            estimate_by_id[plan_id].intervention.reroute_ratio,
            estimate_by_id[plan_id].intervention.signal_change_count,
            estimate_by_id[plan_id].intervention.transit_priority_count,
            plan_id,
        ),
    )
    selected_result = representative[selected_id]
    baseline_candidates = grouped.get(next((p.plan_id for p in plans if p.intervention_level == 0), ""), [])
    baseline = min(baseline_candidates, key=lambda r: r.metrics.total_person_delay_sec) if baseline_candidates else None
    improvement = _improvement(baseline, selected_result)
    estimate = estimate_by_id[selected_id]
    return Recommendation(
        schema_version="1.0",
        incident_id=incident.incident_id,
        recommended_plan_id=selected_id,
        status=RecommendationStatus.SAFE_TO_ACT,
        operational_policy=incident.operational_policy,
        robustness=RobustnessSummary(
            passed_scenarios=round(scores[selected_id] * len(config.required_future_types)),
            tested_scenarios=len(config.required_future_types),
            score=scores[selected_id],
        ),
        expected_improvement=improvement,
        intervention=estimate.intervention,
        pareto_frontier_plan_ids=sorted(frontier),
        reasons=[
            "Passed hard safety constraints",
            "Passed operational policy and uncertainty requirements",
            "Selected as the minimum intervention on the final Pareto frontier",
        ],
        rejected_plans=rejected,
    )


def _improvement(baseline: SimulationResult | None, selected: SimulationResult) -> ExpectedImprovement:
    if baseline is None:
        return ExpectedImprovement(person_delay_percent=0, bus_delay_percent=0, max_queue_percent=0)

    def percent(new: float, old: float) -> float:
        return round((new - old) / old * 100, 2) if old else 0.0

    return ExpectedImprovement(
        person_delay_percent=percent(selected.metrics.total_person_delay_sec, baseline.metrics.total_person_delay_sec),
        bus_delay_percent=percent(selected.metrics.avg_bus_delay_sec, baseline.metrics.avg_bus_delay_sec),
        max_queue_percent=percent(selected.metrics.max_queue_vehicles, baseline.metrics.max_queue_vehicles),
    )


def _empty_recommendation(
    incident: Incident, status: RecommendationStatus, rejected: list[RejectedPlan]
) -> Recommendation:
    return Recommendation(
        schema_version="1.0",
        incident_id=incident.incident_id,
        recommended_plan_id=None,
        status=status,
        operational_policy=incident.operational_policy,
        robustness=RobustnessSummary(passed_scenarios=0, tested_scenarios=0, score=0),
        expected_improvement=ExpectedImprovement(person_delay_percent=0, bus_delay_percent=0, max_queue_percent=0),
        intervention=InterventionSummary(reroute_ratio=0, signal_change_count=0, transit_priority_count=0),
        pareto_frontier_plan_ids=[],
        reasons=["No plan passed every required decision gate"],
        rejected_plans=rejected,
    )
