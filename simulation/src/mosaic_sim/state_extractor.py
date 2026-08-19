from contracts import MobilityState
from contracts.schemas import EdgeState, JunctionState, MobilityNetwork, TransitVehicleState


def extract_state(traci, scenario_id: str, confidence: float = 0.99) -> MobilityState:
    edges = []
    for edge_id in ("E4", "E12", "E6", "A1", "E2", "E15", "E14", "E8", "A3"):
        count = traci.edge.getLastStepVehicleNumber(edge_id)
        speed = max(0.0, traci.edge.getLastStepMeanSpeed(edge_id))
        length = traci.lane.getLength(f"{edge_id}_0")
        capacity = max(1.0, length / 7.5 * 3600 / max(length / 13.9, 1))
        queue = sum(traci.vehicle.getSpeed(v) < 0.1 for v in traci.edge.getLastStepVehicleIDs(edge_id))
        edges.append(EdgeState(edge_id=edge_id, speed_mps=speed, vehicle_count=count,
            queue_length_vehicles=queue, capacity_vehicles_per_hour=capacity,
            occupancy_ratio=min(1.0, traci.edge.getLastStepOccupancy(edge_id) / 100),
            travel_time_sec=max(0.0, traci.edge.getTraveltime(edge_id))))
    junctions = []
    for junction_id in ("J6", "J7"):
        incoming = ["E4", "E13", "R2"] if junction_id == "J6" else ["E12", "E15", "A3"]
        queues = [next((e.queue_length_vehicles for e in edges if e.edge_id == edge), 0) for edge in incoming]
        junctions.append(JunctionState(junction_id=junction_id, pressure=min(1.0, sum(queues) / 20),
            signal_phase=str(traci.trafficlight.getPhase(junction_id)),
            phase_remaining_sec=max(0.0, traci.trafficlight.getNextSwitch(junction_id)-traci.simulation.getTime()),
            max_wait_sec=max((traci.vehicle.getWaitingTime(v) for edge in incoming if edge in traci.edge.getIDList() for v in traci.edge.getLastStepVehicleIDs(edge)), default=0.0)))
    transit = [TransitVehicleState(vehicle_id=v, route_id="BUS_ROUTE_A", passenger_count_estimate=35,
        delay_sec=max(0.0, traci.vehicle.getAccumulatedWaitingTime(v))) for v in traci.vehicle.getIDList() if v.startswith("buses")]
    return MobilityState(schema_version="1.0", timestamp_sec=traci.simulation.getTime(), scenario_id=scenario_id,
        network=MobilityNetwork(edges=edges, junctions=junctions), transit=transit, state_confidence=confidence)
