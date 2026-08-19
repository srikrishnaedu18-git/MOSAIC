"""Persist reproducible SUMO-labelled records for surrogate training."""

import json
from pathlib import Path

from contracts import CandidatePlan, FutureType, Incident, MobilityState
from mosaic_sim import run_counterfactual_detailed


def make_record(state: MobilityState, incident: Incident, plan: CandidatePlan, future: FutureType,
                seed: int) -> dict:
    run = run_counterfactual_detailed(incident, plan, future, seed)
    edges = state.network.edges
    estimate_features = {
        "vehicle_count": sum(edge.vehicle_count for edge in edges),
        "queue_vehicles": sum(edge.queue_length_vehicles for edge in edges),
        "mean_occupancy": sum(edge.occupancy_ratio for edge in edges) / max(len(edges), 1),
        "capacity_reduction": incident.parameters.capacity_reduction_ratio,
        "duration_sec": incident.parameters.expected_duration_sec,
        "intervention_level": plan.intervention_level,
        "signal_changes": len(plan.signal_actions),
        "reroute_ratio": sum(action.target_diversion_ratio for action in plan.route_guidance),
        "transit_priorities": sum(action.enabled for action in plan.transit_priority),
        "future": future.value,
        "seed": seed,
    }
    return {"schema_version": "1.0", "state": state.model_dump(mode="json"),
            "incident": incident.model_dump(mode="json"), "plan": plan.model_dump(mode="json"),
            "features": estimate_features, "target": run.result.model_dump(mode="json"),
            "events": list(run.events), "diagnostics": run.diagnostics,
            "snapshots": {str(k): v.model_dump(mode="json") for k, v in run.snapshots.items()}}


def generate_dataset(output: Path, state: MobilityState, incident: Incident,
                     plans: list[CandidatePlan], seeds: tuple[int, ...] = (42,)) -> int:
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output.open("w", encoding="utf-8") as handle:
        for seed in seeds:
            for plan in plans:
                for future in FutureType:
                    handle.write(json.dumps(make_record(state, incident, plan, future, seed)) + "\n")
                    count += 1
    return count
