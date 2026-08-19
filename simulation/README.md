# MOSAIC Digital Twin / Role 1

Deterministic 12-junction SUMO network with crossing edge `E12`, two alternatives, three
signals, cars and `BUS_ROUTE_A`. It executes canonical plans and returns frozen objects.

```powershell
$env:PYTHONPATH=".\simulation\src;.;$env:SUMO_HOME\tools"
python -m mosaic_sim.cli doctor
python -m mosaic_sim.cli run-baseline
python -m mosaic_sim.cli run-example
pytest
```

Queue means speed below 0.1 m/s. Pressure is incoming queue / 20. Person delay uses one
person/car and 35/bus. Spillback begins at occupancy 0.85. Recovery requires queue ≤2 for
30 seconds after clearance. Confidence 0.99 describes deterministic state availability.

Signals are capped at 20 seconds; routing is SHA-256 seeded; bus priority is bounded to
eight seconds. Stress scales demand/duration; low compliance scales actual guidance. See
`ROLE1_HANDOFF.md`, `CONTRACT_MAPPING.md`, and `PERFORMANCE.md`.

Runtime diagnostics also expose arrived cars/buses, per-edge queue maxima, exact signal
duration changes, route-guidance counts, transit-priority applications, discharge rate,
and scenario lifecycle events. These are internal evidence and do not alter contracts.
