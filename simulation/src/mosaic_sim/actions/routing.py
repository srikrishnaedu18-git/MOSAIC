import hashlib


def selected(vehicle_id: str, seed: int, ratio: float) -> bool:
    digest = hashlib.sha256(f"{seed}:{vehicle_id}".encode()).digest()
    return int.from_bytes(digest[:8], "big") / 2**64 < ratio


def apply_route_guidance(traci, actions, seed: int, compliance: float, seen: set[str]) -> tuple[int, int]:
    eligible = guided = 0
    for vehicle_id in traci.vehicle.getIDList():
        if vehicle_id in seen:
            continue
        seen.add(vehicle_id)
        route = traci.vehicle.getRoute(vehicle_id)
        for action in actions:
            if action.from_edge in route:
                eligible += 1
                if selected(vehicle_id, seed, action.target_diversion_ratio * compliance):
                    traci.vehicle.setRouteID(vehicle_id, action.alternate_route_id)
                    guided += 1
                break
    return eligible, guided
