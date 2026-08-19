# Team Handoff

The shared boundary is frozen as `MOSAIC-CONTRACT-v1.0`. Import Python objects from
`contracts`; do not redefine them inside a role module. Run `.venv/bin/pytest` before
integrating a change.

## Person 1 — Digital Twin / Traffic Simulation

Start from `contracts/examples/candidate_plan.json` and `incident.json`.

Goal: execute a `CandidatePlan` in SUMO and emit canonical `MobilityState` and
`SimulationResult` objects. Produce one result per plan/future combination using
`EXPECTED`, `STRESS`, and `LOW_COMPLIANCE`. Do not redefine contract fields or units.

## Person 2 — AI / Decision Intelligence

Start from `contracts/examples/mobility_state.json` and `incident.json`.

Goal: generate canonical `CandidatePlan[]` and `PlanEstimate[]`, consume eventual
`SimulationResult[]`, and emit a canonical `Recommendation`. Preserve the locked gate
order and Minimum Robust Intervention selector; do not add a weighted-score selector.

## Person 3 — Backend / Orchestration / Integration

Maintain contract stability and connect modules only after their canonical inputs and
outputs validate. Keep `contracts/schemas.py`, `contracts/types.ts`, examples, governance,
and API serialization aligned. Reject schema drift at integration boundaries.

## Person 4 — Frontend / Product

Start from `contracts/types.ts` and all files in `contracts/examples/`.

Goal: build the dashboard entirely against mocks first. Treat IDs as joins, values with
unit suffixes as canonical, and event envelopes as transport only. Later replace fixtures
with HTTP/WebSocket data without changing UI domain types.
