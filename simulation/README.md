# Simulation Module Handoff

Person 1 owns SUMO/TraCI integration and scenario execution.

```text
INPUT:
CandidatePlan
Incident if required

OUTPUT:
MobilityState
SimulationResult
```

Begin with `contracts/examples/candidate_plan.json`. Import models from `contracts` and
emit objects that validate there. Do not redefine structures, enums, IDs, or units in this
module. Real SUMO must remain interchangeable with a mock at the contract boundary.
