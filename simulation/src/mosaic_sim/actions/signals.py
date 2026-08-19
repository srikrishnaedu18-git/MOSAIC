def apply_signal_actions(traci, actions) -> list[dict[str, float | str]]:
    applied = []
    for action in actions:
        if action.delta_green_sec > 20:
            raise ValueError("signal delta exceeds 20-second safety envelope")
        if traci.trafficlight.getRedYellowGreenState(action.junction_id).lower().count("g"):
            remaining = traci.trafficlight.getNextSwitch(action.junction_id) - traci.simulation.getTime()
            traci.trafficlight.setPhaseDuration(action.junction_id, remaining + action.delta_green_sec)
            after = traci.trafficlight.getNextSwitch(action.junction_id) - traci.simulation.getTime()
            applied.append({"junction_id": action.junction_id, "before_sec": remaining,
                            "after_sec": after, "delta_sec": after - remaining})
    return applied
