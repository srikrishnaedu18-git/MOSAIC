# Role 1 Final Handoff

Inputs: `Incident`, `CandidatePlan`, `FutureType`. Outputs: `MobilityState`,
`SimulationResult`. Role 3 calls `get_mobility_state`, `run_counterfactual`, or
`run_counterfactual_batch` from `mosaic_sim`.

Stable IDs: crossing `E12`; signals `J6`, `J7`, `J8`; main `MAIN_ROUTE`; alternatives
`ALT_ROUTE_01`, `ALT_ROUTE_02`; bus `BUS_ROUTE_A`.

```powershell
$env:PYTHONPATH=".\simulation\src;.;$env:SUMO_HOME\tools"
python -m mosaic_sim.cli doctor
python -m mosaic_sim.cli run-baseline
python -m mosaic_sim.cli run-example
pytest
```

Limitations: Python is 3.10 rather than 3.11; railway uses the permitted deterministic
gate abstraction; optional OSMnx/libsumo are absent; recovery observation ends at 1200s.

**ROLE 1 STATUS: READY FOR ROLE 3 INTEGRATION**

## P0 acceptance evidence

The real-SUMO acceptance suite asserts that cars and buses arrive, both requested signal
extensions increase green duration within the 20-second envelope, railway queues reach
upstream edge `E4`, low-compliance guidance is lower than expected guidance, and every
two-plan batch contains exactly one result per plan/future pair. A standalone replay is
metric-identical to its corresponding batch run, proving counterfactual state isolation.

Final verification: **38 tests passed** on 2026-08-20. Frozen contract files have no diff.
