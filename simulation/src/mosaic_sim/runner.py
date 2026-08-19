import shutil
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

import traci

from contracts import CandidatePlan, FutureType, Incident, IncidentType, MobilityState, SimulationResult
from .actions.routing import apply_route_guidance
from .actions.signals import apply_signal_actions
from .actions.transit import apply_transit_priority
from .config import NetworkMissingError, SimulationConfig, SumoUnavailableError
from .contract_adapter import to_result
from .metrics import MetricsTracker
from .scenarios import accident_window, railway_window
from .state_extractor import extract_state
from .validation import validate_plan

ROUTE_IDS = {"MAIN_ROUTE", "ALT_ROUTE_01", "ALT_ROUTE_02", "BUS_ROUTE_A"}
METRIC_EDGES = ("E4", "E12", "E6", "A1", "E2", "E15", "E14", "E8", "A3")


@dataclass(frozen=True)
class CounterfactualRun:
    result: SimulationResult
    snapshots: dict[int, MobilityState]
    events: tuple[dict[str, float | str], ...]
    diagnostics: dict[str, object]


def _start(config: SimulationConfig, seed: int, gui: bool = False, scale: float = 1.0) -> str:
    binary = shutil.which("sumo-gui" if gui else "sumo")
    if not binary: raise SumoUnavailableError("SUMO binary is unavailable")
    if not config.sumocfg.exists(): raise NetworkMissingError(str(config.sumocfg))
    label = f"mosaic-{uuid.uuid4()}"
    traci.start([binary, "-c", str(config.sumocfg), "--seed", str(seed), "--scale", str(scale),
                 "--no-step-log", "true", "--duration-log.disable", "true"], label=label)
    traci.switch(label)
    return label


def get_mobility_state(config: SimulationConfig | None = None, at_sec: int = 120,
                       scenario_id: str = "BASELINE", gui: bool = False) -> MobilityState:
    config = config or SimulationConfig()
    label = _start(config, config.seed, gui=gui)
    try:
        while traci.simulation.getTime() < at_sec and traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
        return extract_state(traci, scenario_id)
    finally:
        traci.close(); del label


def run_counterfactual(incident: Incident, candidate_plan: CandidatePlan, future_type: FutureType,
                       seed: int = 42, config: SimulationConfig | None = None,
                       impact_edges: tuple[str, ...] | None = None) -> SimulationResult:
    return run_counterfactual_detailed(
        incident, candidate_plan, future_type, seed, config, impact_edges
    ).result


def run_counterfactual_detailed(incident: Incident, candidate_plan: CandidatePlan,
                       future_type: FutureType, seed: int = 42,
                       config: SimulationConfig | None = None,
                       impact_edges: tuple[str, ...] | None = None) -> CounterfactualRun:
    config = config or SimulationConfig(seed=seed)
    validate_plan(candidate_plan, config.root / "network.net.xml", ROUTE_IDS)
    window = (railway_window(incident, future_type, config.stress_duration_scale)
              if incident.type == IncidentType.RAILWAY_CLOSURE
              else accident_window(incident, future_type, config.stress_duration_scale))
    demand_scale = config.stress_demand_scale if future_type == FutureType.STRESS else 1.0
    compliance = config.low_compliance_scale if future_type == FutureType.LOW_COMPLIANCE else 1.0
    label = _start(config, seed, scale=demand_scale)
    tracker, seen, priority_served = MetricsTracker(), set(), set()
    eligible = guided = arrived = priority_applications = 0
    pending_signals = list(candidate_plan.signal_actions)
    signal_adjustments: list[dict[str, float | str]] = []
    original_speed = None
    snapshots: dict[int, MobilityState] = {}
    events: list[dict[str, float | str]] = []
    queue_at_close = 0
    released = False
    try:
        while traci.simulation.getTime() < config.duration_sec and traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep(); now = traci.simulation.getTime()
            arrived += len(traci.simulation.getArrivedIDList())
            if int(now) in (300, 600, 900) and int(now) not in snapshots:
                snapshots[int(now)] = extract_state(traci, incident.scenario_id)
            if window.start_sec <= now < window.end_sec:
                if original_speed is None:
                    original_speed = traci.lane.getMaxSpeed(f"{window.affected_edge}_0")
                    events.extend((
                        {"event": "GATE_CLOSING" if incident.type == IncidentType.RAILWAY_CLOSURE else "CAPACITY_LOSS", "time_sec": now},
                        {"event": "GATE_CLOSED" if incident.type == IncidentType.RAILWAY_CLOSURE else "CAPACITY_REDUCED", "time_sec": now},
                    ))
                reduced = max(0.1, original_speed * (1 - window.capacity_reduction))
                traci.lane.setMaxSpeed(f"{window.affected_edge}_0", reduced)
                if pending_signals:
                    applied = apply_signal_actions(traci, pending_signals)
                    signal_adjustments.extend(applied)
                    applied_junctions = {item["junction_id"] for item in applied}
                    pending_signals = [action for action in pending_signals
                                       if action.junction_id not in applied_junctions]
            elif original_speed is not None:
                traci.lane.setMaxSpeed(f"{window.affected_edge}_0", original_speed)
                if not any(event["event"] in ("GATE_OPENING", "CAPACITY_RESTORED") for event in events):
                    events.append({"event": "GATE_OPENING" if incident.type == IncidentType.RAILWAY_CLOSURE else "CAPACITY_RESTORED", "time_sec": now})
                    queue_at_close = sum(traci.vehicle.getSpeed(v) < 0.1 for v in traci.edge.getLastStepVehicleIDs(window.affected_edge))
            e, g = apply_route_guidance(traci, candidate_plan.route_guidance, seed, compliance, seen)
            eligible += e; guided += g
            priority_applications += apply_transit_priority(
                traci, candidate_plan.transit_priority, priority_served
            )
            tracker.observe(traci, now, impact_edges or METRIC_EDGES, window.end_sec,
                            window.affected_edge)
            current_queue = sum(traci.vehicle.getSpeed(v) < 0.1 for v in traci.edge.getLastStepVehicleIDs(window.affected_edge))
            if original_speed is not None and now >= window.end_sec and not released and current_queue < queue_at_close:
                events.append({"event": "RELEASE_WAVE", "time_sec": now}); released = True
            if tracker.recovered_at and not any(event["event"] == "RECOVERED" for event in events):
                events.append({"event": "RECOVERED", "time_sec": tracker.recovered_at})
        ratio = guided / eligible if eligible else 0.0
        result = to_result(f"SIM_{candidate_plan.plan_id}_{future_type.value}_{seed}", candidate_plan.plan_id,
                           future_type, tracker, arrived, ratio, window.end_sec, traci.simulation.getTime())
        return CounterfactualRun(result, snapshots, tuple(events), {
            "eligible_vehicles": eligible, "guided_vehicles": guided,
            "transit_priority_applications": priority_applications,
            "discharge_rate_vehicles_per_sec": tracker.discharge_rate(window.end_sec),
            "incident_start_sec": window.start_sec, "incident_end_sec": window.end_sec,
            "arrived_cars": tracker.arrived_by_type.get("car", 0),
            "arrived_buses": tracker.arrived_by_type.get("bus", 0),
            "upstream_max_queue_vehicles": tracker.max_queue_by_edge.get("E4", 0),
            "signal_adjustments_applied": len(signal_adjustments),
            "signal_adjustments": signal_adjustments,
        })
    finally:
        traci.close(); del label


def run_counterfactual_batch(incident: Incident, plans: list[CandidatePlan], seed: int = 42,
                             config: SimulationConfig | None = None) -> list[SimulationResult]:
    if not 1 <= len(plans) <= 3: raise ValueError("batch requires 1 to 3 finalist plans")
    return [run_counterfactual(incident, plan, future, seed, config)
            for plan in plans for future in FutureType]


def benchmark(incident: Incident, plans: list[CandidatePlan], seed: int = 42) -> tuple[list[SimulationResult], float]:
    started = time.perf_counter(); results = run_counterfactual_batch(incident, plans, seed)
    return results, time.perf_counter() - started
