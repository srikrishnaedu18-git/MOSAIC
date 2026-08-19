"""Validation tests for MOSAIC-CONTRACT-v1.0."""

import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from contracts import (
    CandidatePlan,
    Incident,
    MobilityState,
    PlanEstimate,
    Recommendation,
    SimulationResult,
)

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"
CONTRACT_EXAMPLES = {
    "mobility_state.json": MobilityState,
    "incident.json": Incident,
    "candidate_plan.json": CandidatePlan,
    "plan_estimate.json": PlanEstimate,
    "simulation_result.json": SimulationResult,
    "recommendation.json": Recommendation,
}


def load_example(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize(("filename", "model"), CONTRACT_EXAMPLES.items())
def test_each_example_validates(filename: str, model: type) -> None:
    parsed = model.model_validate(load_example(filename))
    assert parsed.schema_version == "1.0"


def test_missing_required_field_fails() -> None:
    payload = load_example("incident.json")
    del payload["incident_id"]
    with pytest.raises(ValidationError):
        Incident.model_validate(payload)


def test_invalid_enum_fails() -> None:
    payload = load_example("incident.json")
    payload["severity"] = "SEVERE"
    with pytest.raises(ValidationError):
        Incident.model_validate(payload)


@pytest.mark.parametrize("invalid_ratio", [-0.01, 1.01])
def test_ratio_outside_unit_interval_fails(invalid_ratio: float) -> None:
    payload = load_example("candidate_plan.json")
    payload["route_guidance"][0]["target_diversion_ratio"] = invalid_ratio
    with pytest.raises(ValidationError):
        CandidatePlan.model_validate(payload)


@pytest.mark.parametrize(
    ("filename", "path", "model"),
    [
        ("mobility_state.json", ("timestamp_sec",), MobilityState),
        ("mobility_state.json", ("network", "edges", 0, "vehicle_count"), MobilityState),
        ("simulation_result.json", ("metrics", "recovery_time_sec"), SimulationResult),
    ],
)
def test_negative_count_or_time_fails(filename: str, path: tuple, model: type) -> None:
    payload = copy.deepcopy(load_example(filename))
    target = payload
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = -1
    with pytest.raises(ValidationError):
        model.model_validate(payload)


def test_wrong_schema_version_fails() -> None:
    payload = load_example("plan_estimate.json")
    payload["schema_version"] = "2.0"
    with pytest.raises(ValidationError):
        PlanEstimate.model_validate(payload)


def test_unknown_field_fails_loudly() -> None:
    payload = load_example("candidate_plan.json")
    payload["weighted_score"] = 99
    with pytest.raises(ValidationError):
        CandidatePlan.model_validate(payload)


def test_safe_recommendation_requires_plan() -> None:
    payload = load_example("recommendation.json")
    payload["recommended_plan_id"] = None
    with pytest.raises(ValidationError):
        Recommendation.model_validate(payload)
