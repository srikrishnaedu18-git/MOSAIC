# Role 1 Contract Mapping

`MOSAIC-CONTRACT-v1.0` is authoritative. Role 1 consumes every canonical `CandidatePlan`
action and the `Incident` type, stable location, timing, capacity/duration, lane and gate
parameters. It produces every canonical `MobilityState` and `SimulationResult` field and
supports `EXPECTED`, `STRESS`, `LOW_COMPLIANCE`. Units remain seconds, metres/second,
vehicles/hour, vehicles and 0–1 ratios. No frozen model is duplicated.
