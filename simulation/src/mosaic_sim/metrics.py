from dataclasses import dataclass, field
from statistics import mean


@dataclass
class MetricsTracker:
    departures: dict[str, float] = field(default_factory=dict)
    vehicle_types: dict[str, str] = field(default_factory=dict)
    travel_times: list[float] = field(default_factory=list)
    person_delay: float = 0.0
    bus_wait_samples: list[float] = field(default_factory=list)
    max_queue: int = 0
    spillback_events: int = 0
    max_wait: float = 0.0
    max_utilization: float = 0.0
    recovered_at: float | None = None
    below_recovery_since: float | None = None
    previously_spilling: bool = False
    queue_series: list[tuple[float, int]] = field(default_factory=list)
    max_queue_by_edge: dict[str, int] = field(default_factory=dict)
    arrived_by_type: dict[str, int] = field(default_factory=dict)

    def observe(self, traci, now: float, relevant_edges: tuple[str, ...], incident_end: float,
                recovery_edge: str) -> None:
        for vehicle in traci.simulation.getDepartedIDList():
            self.departures[vehicle] = now
            self.vehicle_types[vehicle] = traci.vehicle.getTypeID(vehicle)
        for vehicle in traci.simulation.getArrivedIDList():
            if vehicle in self.departures:
                self.travel_times.append(now - self.departures[vehicle])
                vehicle_type = self.vehicle_types.get(vehicle, "unknown")
                self.arrived_by_type[vehicle_type] = self.arrived_by_type.get(vehicle_type, 0) + 1
        total_queue = 0
        spilling = False
        for edge in relevant_edges:
            vehicles = traci.edge.getLastStepVehicleIDs(edge)
            queue = sum(traci.vehicle.getSpeed(v) < 0.1 for v in vehicles)
            total_queue += queue
            self.max_queue_by_edge[edge] = max(self.max_queue_by_edge.get(edge, 0), queue)
            occupancy = min(1.0, traci.edge.getLastStepOccupancy(edge) / 100)
            self.max_utilization = max(self.max_utilization, occupancy)
            spilling |= occupancy >= 0.85
            self.max_wait = max(self.max_wait, max((traci.vehicle.getWaitingTime(v) for v in vehicles), default=0))
        self.max_queue = max(self.max_queue, total_queue)
        self.queue_series.append((now, total_queue))
        if spilling and not self.previously_spilling:
            self.spillback_events += 1
        self.previously_spilling = spilling
        for vehicle in traci.vehicle.getIDList():
            wait = traci.vehicle.getAccumulatedWaitingTime(vehicle)
            occupancy = 35 if self.vehicle_types.get(vehicle) == "bus" else 1
            if traci.vehicle.getSpeed(vehicle) < 0.1:
                self.person_delay += occupancy
            if self.vehicle_types.get(vehicle) == "bus":
                self.bus_wait_samples.append(wait)
        if now < incident_end:
            return
        recovery_queue = sum(traci.vehicle.getSpeed(v) < 0.1
                             for v in traci.edge.getLastStepVehicleIDs(recovery_edge))
        if recovery_queue <= 2:
            self.below_recovery_since = self.below_recovery_since or now
            if now - self.below_recovery_since >= 30:
                self.recovered_at = self.recovered_at or now
        else:
            self.below_recovery_since = None

    @property
    def average_travel_time(self) -> float:
        return mean(self.travel_times) if self.travel_times else 0.0

    @property
    def p95_travel_time(self) -> float:
        if not self.travel_times: return 0.0
        values = sorted(self.travel_times)
        return values[min(len(values)-1, round(0.95*(len(values)-1)))]

    def discharge_rate(self, incident_end: float, window_sec: float = 60) -> float:
        samples = [(time, queue) for time, queue in self.queue_series
                   if incident_end <= time <= incident_end + window_sec]
        if len(samples) < 2: return 0.0
        return max(0.0, (samples[0][1] - samples[-1][1]) / window_sec)
