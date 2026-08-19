from contracts import FutureType, Incident
from .base import IncidentWindow


def accident_window(incident: Incident, future: FutureType, stress_scale: float) -> IncidentWindow:
    duration = incident.parameters.expected_duration_sec * (stress_scale if future == FutureType.STRESS else 1)
    return IncidentWindow(incident.start_time_sec, incident.start_time_sec + duration,
        incident.location.edge_id or "E12", incident.parameters.capacity_reduction_ratio)
