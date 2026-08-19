import json
from pathlib import Path

import pytest

from contracts import CandidatePlan, FutureType, Incident, MobilityState, SimulationResult
from mosaic_sim.actions.routing import selected
from mosaic_sim.config import PlanValidationError, SimulationConfig
from mosaic_sim.runner import (ROUTE_IDS, get_mobility_state, run_counterfactual,
                               run_counterfactual_batch, run_counterfactual_detailed)
from mosaic_sim.scenarios import accident_window, railway_window
from mosaic_sim.validation import validate_plan

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def example(model, name):
    return model.model_validate_json((EXAMPLES / name).read_text())


def test_network_and_contract_state_from_real_sumo():
    state = get_mobility_state(at_sec=120, scenario_id="RAILWAY_001")
    assert isinstance(state, MobilityState)
    assert {"E12"}.issubset(edge.edge_id for edge in state.network.edges)
    assert {"J6", "J7"}.issubset(j.junction_id for j in state.network.junctions)


def test_same_seed_real_counterfactual_is_reproducible():
    incident = example(Incident, "incident.json")
    plan = example(CandidatePlan, "candidate_plan.json")
    first = run_counterfactual(incident, plan, FutureType.EXPECTED, seed=42)
    second = run_counterfactual(incident, plan, FutureType.EXPECTED, seed=42)
    assert isinstance(first, SimulationResult)
    assert first.metrics == second.metrics
    assert first.metrics.max_queue_vehicles > 0
    assert first.metrics.network_throughput_vehicles > 0


def test_real_railway_lifecycle_snapshots_and_priority():
    incident = example(Incident, "incident.json")
    plan = example(CandidatePlan, "candidate_plan.json")
    run = run_counterfactual_detailed(incident, plan, FutureType.EXPECTED, seed=7)
    names = {event["event"] for event in run.events}
    assert {"GATE_CLOSING", "GATE_CLOSED", "GATE_OPENING", "RELEASE_WAVE", "RECOVERED"} <= names
    assert {300, 600, 900} <= set(run.snapshots)
    assert run.diagnostics["discharge_rate_vehicles_per_sec"] > 0
    assert run.diagnostics["transit_priority_applications"] > 0
    assert run.result.metrics.recovery_time_sec > 0
    assert run.diagnostics["arrived_cars"] > 0
    assert run.diagnostics["arrived_buses"] > 0
    assert run.diagnostics["upstream_max_queue_vehicles"] > 0
    adjustments = run.diagnostics["signal_adjustments"]
    assert run.diagnostics["signal_adjustments_applied"] == len(plan.signal_actions)
    assert all(item["after_sec"] > item["before_sec"] for item in adjustments)
    assert all(0 < item["delta_sec"] <= 20 for item in adjustments)
    disabled = plan.model_copy(update={"plan_id": "NO_TRANSIT_PRIORITY", "transit_priority": []})
    without_priority = run_counterfactual_detailed(incident, disabled, FutureType.EXPECTED, seed=7)
    assert without_priority.diagnostics["transit_priority_applications"] == 0
    assert run.result.metrics.avg_bus_delay_sec != without_priority.result.metrics.avg_bus_delay_sec


def test_real_accident_capacity_loss_queue_and_recovery():
    incident = example(Incident, "incident.json")
    incident = incident.model_copy(update={"type": "ACCIDENT", "parameters":
        incident.parameters.model_copy(update={"capacity_reduction_ratio": .7,
            "gate_closure_eta_sec": None, "gate_reopen_eta_sec": None, "lanes_blocked": 1})})
    plan = example(CandidatePlan, "candidate_plan.json")
    run = run_counterfactual_detailed(incident, plan, FutureType.EXPECTED, seed=11)
    names = {event["event"] for event in run.events}
    assert {"CAPACITY_LOSS", "CAPACITY_REDUCED", "CAPACITY_RESTORED", "RECOVERED"} <= names
    assert run.result.metrics.max_queue_vehicles > 0
    assert run.result.metrics.recovery_time_sec > 0


def test_plan_validation_rejects_unknown_and_unsafe_actions():
    plan = example(CandidatePlan, "candidate_plan.json")
    bad = plan.model_copy(update={"signal_actions": [plan.signal_actions[0].model_copy(
        update={"junction_id": "UNKNOWN"})]})
    with pytest.raises(PlanValidationError, match="unknown"):
        validate_plan(bad, SimulationConfig().root / "network.net.xml", ROUTE_IDS)


def test_route_selection_is_seeded_and_respects_zero():
    assert not selected("vehicle-1", 42, 0)
    assert [selected(f"v{i}", 42, .1) for i in range(100)] == [selected(f"v{i}", 42, .1) for i in range(100)]


def test_future_windows_change_only_declared_uncertainty():
    incident = example(Incident, "incident.json")
    expected = railway_window(incident, FutureType.EXPECTED, 1.35)
    stress = railway_window(incident, FutureType.STRESS, 1.35)
    low = railway_window(incident, FutureType.LOW_COMPLIANCE, 1.35)
    assert stress.end_sec > expected.end_sec
    assert low == expected

    accident = incident.model_copy(update={"type": "ACCIDENT"})
    assert accident_window(accident, FutureType.STRESS, 1.35).end_sec > accident_window(
        accident, FutureType.EXPECTED, 1.35).end_sec


def test_low_compliance_applies_less_guidance_than_expected():
    incident = example(Incident, "incident.json")
    plan = example(CandidatePlan, "candidate_plan.json")
    expected = run_counterfactual_detailed(incident, plan, FutureType.EXPECTED, seed=19)
    low = run_counterfactual_detailed(incident, plan, FutureType.LOW_COMPLIANCE, seed=19)
    assert low.result.metrics.route_guidance_ratio < expected.result.metrics.route_guidance_ratio
    assert low.diagnostics["guided_vehicles"] < expected.diagnostics["guided_vehicles"]


def test_two_plan_batch_has_exact_pairs_and_no_state_leakage():
    incident = example(Incident, "incident.json")
    first = example(CandidatePlan, "candidate_plan.json")
    second = first.model_copy(update={"plan_id": "PLAN_BATCH_2"})
    batch = run_counterfactual_batch(incident, [first, second], seed=23)
    expected_pairs = {(plan.plan_id, future) for plan in (first, second) for future in FutureType}
    assert len(batch) == 6
    assert {(result.plan_id, result.future_type) for result in batch} == expected_pairs
    standalone = run_counterfactual(incident, first, FutureType.EXPECTED, seed=23)
    from_batch = next(result for result in batch
                      if result.plan_id == first.plan_id and result.future_type == FutureType.EXPECTED)
    assert from_batch.metrics == standalone.metrics
