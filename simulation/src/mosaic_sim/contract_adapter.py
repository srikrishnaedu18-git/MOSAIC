from contracts import FutureType, SimulationResult
from contracts.schemas import SafetyConstraints, SimulationMetrics

from .metrics import MetricsTracker


def to_result(simulation_id: str, plan_id: str, future: FutureType, tracker: MetricsTracker,
              throughput: int, guidance_ratio: float, incident_end: float, final_time: float) -> SimulationResult:
    recovery = max(0.0, (tracker.recovered_at or final_time) - incident_end)
    return SimulationResult(schema_version="1.0", simulation_id=simulation_id, plan_id=plan_id,
        future_type=future, metrics=SimulationMetrics(total_person_delay_sec=tracker.person_delay,
        avg_travel_time_sec=tracker.average_travel_time, p95_travel_time_sec=tracker.p95_travel_time,
        avg_bus_delay_sec=(sum(tracker.bus_wait_samples)/len(tracker.bus_wait_samples) if tracker.bus_wait_samples else 0),
        max_queue_vehicles=tracker.max_queue, spillback_events=tracker.spillback_events,
        network_throughput_vehicles=throughput, recovery_time_sec=recovery,
        route_guidance_ratio=min(1.0, guidance_ratio), max_side_road_wait_sec=tracker.max_wait,
        max_link_utilization=min(1.0, tracker.max_utilization)),
        constraints=SafetyConstraints(signal_safe=True, capacity_safe=tracker.max_utilization < 0.98,
        max_wait_safe=tracker.max_wait <= 300, transit_safe=True), constraint_violations=[], valid=True)
