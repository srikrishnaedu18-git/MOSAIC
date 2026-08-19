# MOSAIC Shared Contracts

## Frozen version

The shared contract is **MOSAIC-CONTRACT-v1.0**. Every top-level domain object carries
`"schema_version": "1.0"`. Python models in `contracts/schemas.py` are the single source
of truth; `contracts/types.ts` is the manually maintained frontend mirror.

## Canonical objects

1. `MobilityState` — current edge, junction, and transit state plus confidence.
2. `Incident` — supplied disruption, location, timing, parameters, and policy.
3. `CandidatePlan` — stable-ID signal, route-guidance, and transit-priority actions.
4. `PlanEstimate` — fast surrogate prediction and feasibility result, not SUMO truth.
5. `SimulationResult` — one SUMO counterfactual result for a specified future.
6. `Recommendation` — operator-facing outcome after safety, policy, and robustness gates.

Nested structures are explicit and reject unknown fields. Lists are present even when
empty. Stable identifiers—not display labels or list positions—link objects.

## Required and optional fields

All fields shown in the six example files are required unless listed here:

- `Incident.location.edge_id` and `junction_id` are required keys and individually
  nullable, but at least one must contain a stable ID.
- `Incident.parameters.lanes_blocked`, `gate_closure_eta_sec`, and
  `gate_reopen_eta_sec` are required nullable keys so the same explicit shape supports
  both MVP cases.
- `Recommendation.recommended_plan_id` is a required nullable key. It must contain an ID for `SAFE_TO_ACT`
  and must be null for `REJECTED`, `NEEDS_REVIEW`, or `INSUFFICIENT_CONFIDENCE`.
- Action, reason, rejection, network, and transit arrays use safe empty-list defaults and
  are always represented by arrays when canonical models are serialized.

## Units

| Quantity | Unit / representation |
| --- | --- |
| Time | seconds |
| Speed | metres/second |
| Distance | metres |
| Capacity | vehicles/hour |
| Ratios | `0.0–1.0` |
| Confidence | `0.0–1.0` |
| Percent improvement | percentage number only in `*_percent` fields |
| Passenger counts | integer estimate/count |
| Queues | vehicles |

Counts and times are non-negative. Capacity is positive. Field suffixes make unit
assumptions explicit.

## Frozen enums

- `IncidentType`: `RAILWAY_CLOSURE`, `ACCIDENT`, `ROAD_CLOSURE`, `DEMAND_SURGE`,
  `WEATHER`, `EMERGENCY`. The MVP supports the first two; the rest reserve compatibility.
- `IncidentSeverity`: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.
- `FutureType`: `EXPECTED`, `STRESS`, `LOW_COMPLIANCE`.
- `RecommendationStatus`: `SAFE_TO_ACT`, `REJECTED`, `NEEDS_REVIEW`,
  `INSUFFICIENT_CONFIDENCE`.
- `OperationalPolicy`: `BALANCED`, `TRANSIT_PRIORITY`, `EMERGENCY`. `BALANCED` is the
  MVP default.

## Ownership

| Object           | Producer           | Consumer                        |
| ---------------- | ------------------ | ------------------------------- |
| MobilityState    | Simulation         | AI + Backend + Frontend         |
| Incident         | Backend/UI         | Simulation + AI                 |
| CandidatePlan    | AI                 | Simulation + Backend + Frontend |
| PlanEstimate     | AI surrogate       | AI + Backend + Frontend         |
| SimulationResult | Simulation         | AI + Backend + Frontend         |
| Recommendation   | AI decision engine | Backend + Frontend              |

## Canonical data flow

```text
USER / SCENARIO
      │
      ▼
   Incident
      │
      ▼
Simulation ───────► MobilityState
                         │
                         ▼
                    AI ENGINE
                         │
                         ▼
                   CandidatePlan[]
                         │
                 ┌───────┴────────┐
                 ▼                ▼
           PlanEstimate[]    SUMO finalists
                                  │
                                  ▼
                          SimulationResult[]
                                  │
                                  ▼
                             AI DECISION
                                  │
                                  ▼
                           Recommendation
                                  │
                                  ▼
                                 UI
```

Mock simulation and AI implementations may be replaced without changing these shapes.

## WebSocket transport envelope

The transport envelope is not a seventh domain object:

```json
{
  "event_type": "MOBILITY_STATE",
  "payload": {}
}
```

Frozen event names are `MOBILITY_STATE`, `INCIDENT`, `CANDIDATE_PLAN`, `PLAN_ESTIMATE`,
`SIMULATION_RESULT`, and `RECOMMENDATION`. `payload` must be the corresponding canonical
object and must validate before publication or after receipt. The Python transport model
is `backend.app.websocket.WebSocketEventEnvelope`; its TypeScript mirror is
`WebSocketEvent`.

## Change control

> After `MOSAIC-CONTRACT-v1.0` is frozen, no shared field may be renamed, removed, have its unit changed, or have its semantics changed without explicit agreement from the integration lead and affected module owners.

Backward-compatible optional additions must be documented here, mirrored in TypeScript,
provided in examples where relevant, and covered by tests. Contract changes require a
version decision before merging; modules must never carry private copies of these models.
