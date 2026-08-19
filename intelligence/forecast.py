"""Confidence-aware short-horizon traffic forecasting and impact propagation."""

from dataclasses import dataclass

from contracts import Incident, MobilityState


@dataclass(frozen=True)
class EdgeForecast:
    edge_id: str
    horizon_sec: int
    queue_length_vehicles: int
    speed_mps: float
    utilization: float
    confidence: float


@dataclass(frozen=True)
class ImpactZone:
    edge_ids: tuple[str, ...]
    junction_ids: tuple[str, ...]
    severity: float


def forecast_state(
    state: MobilityState,
    incident: Incident,
    horizons_sec: tuple[int, ...] = (300, 600, 900),
) -> list[EdgeForecast]:
    """Produce conservative forecasts without claiming simulation fidelity."""
    incident_edge = incident.location.edge_id
    duration = max(incident.parameters.expected_duration_sec, 1.0)
    forecasts: list[EdgeForecast] = []
    for horizon in horizons_sec:
        active_fraction = max(0.0, min(1.0, (duration - horizon) / duration))
        for edge in state.network.edges:
            directly_affected = edge.edge_id == incident_edge
            reduction = incident.parameters.capacity_reduction_ratio if directly_affected else 0.0
            pressure = edge.occupancy_ratio + reduction * (0.35 + 0.35 * active_fraction)
            utilization = min(1.0, max(0.0, pressure))
            growth = max(0.0, utilization - 0.65) * horizon / 30.0
            queue = max(0, round(edge.queue_length_vehicles + growth))
            speed_factor = max(0.1, 1.0 - max(0.0, utilization - 0.55))
            confidence = max(0.05, state.state_confidence * (1.0 - 0.00035 * horizon))
            forecasts.append(
                EdgeForecast(
                    edge_id=edge.edge_id,
                    horizon_sec=horizon,
                    queue_length_vehicles=queue,
                    speed_mps=round(edge.speed_mps * speed_factor, 3),
                    utilization=round(utilization, 3),
                    confidence=round(confidence, 3),
                )
            )
    return forecasts


def dynamic_impact_zone(
    state: MobilityState,
    incident: Incident,
    forecasts: list[EdgeForecast],
    downstream_edges: dict[str, tuple[str, ...]] | None = None,
) -> ImpactZone:
    """Identify affected stable IDs, optionally propagating over supplied topology."""
    hot = {item.edge_id for item in forecasts if item.utilization >= 0.85}
    if incident.location.edge_id:
        hot.add(incident.location.edge_id)
        hot.update((downstream_edges or {}).get(incident.location.edge_id, ()))
    known_edges = {edge.edge_id for edge in state.network.edges}
    edge_ids = tuple(sorted(hot & known_edges))
    junction_ids = {junction.junction_id for junction in state.network.junctions if junction.pressure >= 0.7}
    if incident.location.junction_id:
        junction_ids.add(incident.location.junction_id)
    severity = max((item.utilization for item in forecasts if item.edge_id in edge_ids), default=0.0)
    return ImpactZone(edge_ids, tuple(sorted(junction_ids)), round(severity, 3))
