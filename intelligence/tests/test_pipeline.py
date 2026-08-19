import json
from pathlib import Path

import pytest

from contracts import FutureType, Incident, MobilityState, SimulationResult
from contracts.schemas import SafetyConstraints, SimulationMetrics
from intelligence import IntelligencePipeline, NetworkTopology

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def load(model, filename):
    return model.model_validate_json((EXAMPLES / filename).read_text(encoding="utf-8"))


@pytest.fixture
def inputs():
    return load(MobilityState, "mobility_state.json"), load(Incident, "incident.json")


def simulation(plan_id: str, future: FutureType, delay: float, safe: bool = True) -> SimulationResult:
    return SimulationResult(
        schema_version="1.0",
        simulation_id=f"{plan_id}_{future.value}",
        plan_id=plan_id,
        future_type=future,
        metrics=SimulationMetrics(
            total_person_delay_sec=delay, avg_travel_time_sec=delay / 4,
            p95_travel_time_sec=delay / 3, avg_bus_delay_sec=delay / 20,
            max_queue_vehicles=round(delay / 60), spillback_events=0 if safe else 1,
            network_throughput_vehicles=800, recovery_time_sec=delay / 2,
            route_guidance_ratio=0.05, max_side_road_wait_sec=60, max_link_utilization=0.8,
        ),
        constraints=SafetyConstraints(
            signal_safe=safe, capacity_safe=safe, max_wait_safe=safe, transit_safe=safe
        ),
        constraint_violations=[] if safe else ["unsafe test result"], valid=True,
    )


def test_analysis_emits_canonical_bounded_outputs(inputs):
    state, incident = inputs
    pipeline = IntelligencePipeline(NetworkTopology(
        downstream_edges={"E12": ("E12",)},
        alternate_routes={"E12": ("ALT_ROUTE_01", "ALT_ROUTE_02")},
    ))
    output = pipeline.analyze(state, incident)
    assert len(output.forecasts) == len(state.network.edges) * 3
    assert output.impact_zone.edge_ids == ("E12",)
    assert 1 <= len(output.candidates) <= 10
    assert 1 <= len(output.finalists) <= 3
    assert len(output.estimates) == len(output.candidates)
    assert all(plan.incident_id == incident.incident_id for plan in output.candidates)
    assert all(item.schema_version == "1.0" for item in output.estimates)
    assert any(plan.route_guidance for plan in output.candidates)


def test_scenario_mismatch_is_rejected(inputs):
    state, incident = inputs
    changed = incident.model_copy(update={"scenario_id": "OTHER"})
    with pytest.raises(ValueError, match="scenario_id"):
        IntelligencePipeline().analyze(state, changed)


def test_decision_selects_minimum_robust_safe_intervention(inputs):
    state, incident = inputs
    pipeline = IntelligencePipeline(NetworkTopology(alternate_routes={"E12": ("ALT",)}))
    analysis = pipeline.analyze(state, incident)
    results = [
        simulation(plan.plan_id, future, 1500 - plan.intervention_level * 100,
                   safe=plan.intervention_level >= 2)
        for plan in analysis.candidates for future in FutureType
    ]
    recommendation = pipeline.decide(state, incident, results).recommendation
    assert recommendation is not None
    assert recommendation.status.value == "SAFE_TO_ACT"
    assert recommendation.recommended_plan_id == f"{incident.incident_id}_L2"
    assert recommendation.robustness.score == 1.0
    assert recommendation.rejected_plans


def test_missing_uncertainty_results_requires_review(inputs):
    state, incident = inputs
    pipeline = IntelligencePipeline()
    analysis = pipeline.analyze(state, incident)
    one_result = [simulation(analysis.candidates[0].plan_id, FutureType.EXPECTED, 1200)]
    recommendation = pipeline.decide(state, incident, one_result).recommendation
    assert recommendation is not None
    assert recommendation.recommended_plan_id is None
    assert recommendation.status.value == "NEEDS_REVIEW"


def test_duplicate_expected_runs_do_not_satisfy_uncertainty_gate(inputs):
    state, incident = inputs
    pipeline = IntelligencePipeline()
    plan_id = pipeline.analyze(state, incident).candidates[0].plan_id
    duplicates = [simulation(plan_id, FutureType.EXPECTED, 1200 + index) for index in range(3)]
    recommendation = pipeline.decide(state, incident, duplicates).recommendation
    assert recommendation is not None
    assert recommendation.status.value == "NEEDS_REVIEW"


def test_all_public_contract_outputs_serialize(inputs):
    state, incident = inputs
    output = IntelligencePipeline().analyze(state, incident)
    payload = {
        "candidates": [item.model_dump(mode="json") for item in output.candidates],
        "estimates": [item.model_dump(mode="json") for item in output.estimates],
    }
    assert json.loads(json.dumps(payload)) == payload
