from contracts import FutureType, Incident
from .base import IncidentWindow


def railway_window(incident: Incident, future: FutureType, stress_scale: float) -> IncidentWindow:
    start = incident.start_time_sec + (incident.parameters.gate_closure_eta_sec or 0)
    if incident.parameters.gate_reopen_eta_sec is not None:
        duration = incident.parameters.gate_reopen_eta_sec - (incident.parameters.gate_closure_eta_sec or 0)
    else:
        duration = incident.parameters.expected_duration_sec
    if future == FutureType.STRESS:
        duration *= stress_scale
    return IncidentWindow(start, start + max(1, duration), incident.location.edge_id or "E12", 1.0)
