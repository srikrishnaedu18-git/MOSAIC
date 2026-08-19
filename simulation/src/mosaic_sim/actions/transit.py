def apply_transit_priority(traci, actions, served: set[str], max_extension_sec: float = 8.0) -> int:
    if not any(action.enabled and action.route_id == "BUS_ROUTE_A" for action in actions):
        return 0
    applications = 0
    approaches = (("E4", "J6"), ("E12", "J7"))
    for edge, junction in approaches:
        buses = [vehicle for vehicle in traci.edge.getLastStepVehicleIDs(edge)
                 if vehicle.startswith("buses") and vehicle not in served]
        if buses:
            state = traci.trafficlight.getRedYellowGreenState(junction)
            if "G" in state or "g" in state:
                remaining = traci.trafficlight.getNextSwitch(junction) - traci.simulation.getTime()
                traci.trafficlight.setPhaseDuration(junction, remaining + max_extension_sec)
                served.update(buses)
                applications += 1
    return applications
