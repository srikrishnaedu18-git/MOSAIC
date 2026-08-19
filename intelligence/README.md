# Intelligence Module Handoff

Person 2 owns forecasting, propagation, candidate generation, screening, surrogate
estimation, robustness, Pareto processing, and Minimum Robust Intervention selection.

```text
INPUT:
MobilityState
Incident
SimulationResult[]

OUTPUT:
CandidatePlan[]
PlanEstimate[]
Recommendation
```

Begin with `contracts/examples/mobility_state.json` and `incident.json`. Import models
from `contracts`; do not redefine structures or treat `PlanEstimate` as simulation truth.
