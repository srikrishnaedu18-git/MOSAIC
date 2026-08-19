from pathlib import Path

import sumolib

from contracts import CandidatePlan
from ..config import PlanValidationError


def validate_plan(plan: CandidatePlan, network_file: Path, route_ids: set[str]) -> None:
    net = sumolib.net.readNet(str(network_file), withPrograms=True)
    edges = {edge.getID() for edge in net.getEdges()}
    junctions = {node.getID() for node in net.getNodes()}
    signals = {tls.getID() for tls in net.getTrafficLights()}
    errors = []
    for action in plan.signal_actions:
        if action.junction_id not in junctions or action.junction_id not in signals:
            errors.append(f"unknown signal junction: {action.junction_id}")
        if action.delta_green_sec > 20:
            errors.append(f"unsafe signal adjustment at {action.junction_id}")
    for action in plan.route_guidance:
        if action.from_edge not in edges:
            errors.append(f"unknown edge: {action.from_edge}")
        if action.alternate_route_id not in route_ids:
            errors.append(f"unknown alternate route: {action.alternate_route_id}")
    for action in plan.transit_priority:
        if action.route_id != "BUS_ROUTE_A":
            errors.append(f"unknown transit route: {action.route_id}")
    if errors:
        raise PlanValidationError("; ".join(errors))
