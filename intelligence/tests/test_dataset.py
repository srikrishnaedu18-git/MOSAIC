import json
from pathlib import Path

from contracts import CandidatePlan, FutureType, Incident, MobilityState, SimulationResult
from intelligence.dataset import make_record
from intelligence.surrogate import XGBoostSurrogate
from mosaic_sim.runner import CounterfactualRun

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def load(model, name):
    return model.model_validate_json((EXAMPLES / name).read_text())


def test_dataset_record_contains_inputs_target_events_and_snapshots(monkeypatch):
    state = load(MobilityState, "mobility_state.json")
    incident = load(Incident, "incident.json")
    plan = load(CandidatePlan, "candidate_plan.json")
    result = load(SimulationResult, "simulation_result.json")
    fake = CounterfactualRun(result, {300: state}, ({"event": "GATE_CLOSED", "time_sec": 250.0},),
                             {"guided_vehicles": 2})
    monkeypatch.setattr("intelligence.dataset.run_counterfactual_detailed", lambda *args: fake)
    record = make_record(state, incident, plan, FutureType.EXPECTED, 42)
    assert record["target"]["simulation_id"] == result.simulation_id
    assert record["features"]["future"] == "EXPECTED"
    assert "300" in record["snapshots"]
    json.dumps(record)


def test_trained_xgboost_models_emit_canonical_estimates():
    state = load(MobilityState, "mobility_state.json")
    incident = load(Incident, "incident.json")
    plan = load(CandidatePlan, "candidate_plan.json")
    model_dir = Path(__file__).parents[1] / "models" / "xgboost"
    estimates = XGBoostSurrogate(model_dir)(state, incident, [plan])
    assert len(estimates) == 1
    assert estimates[0].plan_id == plan.plan_id
    assert estimates[0].surrogate_confidence == .75
