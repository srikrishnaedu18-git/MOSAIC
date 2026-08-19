"""Bounded, stable-ID candidate intervention generation."""

from contracts import CandidatePlan, Incident, MobilityState
from contracts.schemas import RouteGuidanceAction, SignalAction, TransitPriorityAction

from .forecast import ImpactZone


def generate_candidates(
    state: MobilityState,
    incident: Incident,
    zone: ImpactZone,
    alternate_routes: dict[str, tuple[str, ...]] | None = None,
    limit: int = 8,
) -> list[CandidatePlan]:
    """Generate baseline plus escalating interventions, capped at 6--10 plans."""
    limit = max(1, min(10, limit))
    junctions = list(zone.junction_ids) or [j.junction_id for j in state.network.junctions]
    transit_routes = sorted({vehicle.route_id for vehicle in state.transit})
    incident_edge = incident.location.edge_id
    routes = list((alternate_routes or {}).get(incident_edge or "", ()))
    plans: list[CandidatePlan] = []
    levels = range(0, min(5, limit - 1) + 1)
    for level in levels:
        signal_count = min(len(junctions), max(0, level - 1))
        signal_actions = [
            SignalAction(junction_id=junction_id, phase="INCIDENT_RELIEF", delta_green_sec=float(2 * level))
            for junction_id in junctions[:signal_count]
        ]
        diversion = min(0.25, level * 0.05)
        route_guidance = []
        if level >= 2 and incident_edge and routes:
            route_guidance.append(
                RouteGuidanceAction(
                    from_edge=incident_edge,
                    alternate_route_id=routes[min(level - 2, len(routes) - 1)],
                    target_diversion_ratio=diversion,
                )
            )
        transit_priority = [
            TransitPriorityAction(route_id=route_id, enabled=True) for route_id in transit_routes[:1]
        ] if level >= 3 else []
        plans.append(
            CandidatePlan(
                schema_version="1.0",
                plan_id=f"{incident.incident_id}_L{level}",
                incident_id=incident.incident_id,
                intervention_level=level,
                signal_actions=signal_actions,
                route_guidance=route_guidance,
                transit_priority=transit_priority,
            )
        )
    return plans[:limit]
