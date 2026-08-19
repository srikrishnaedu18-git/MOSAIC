from dataclasses import dataclass


@dataclass(frozen=True)
class IncidentWindow:
    start_sec: float
    end_sec: float
    affected_edge: str
    capacity_reduction: float
