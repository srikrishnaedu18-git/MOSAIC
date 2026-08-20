You are **Role 3 — Backend, Orchestration & Integration Lead** for a 4-person hackathon team building **MOSAIC v4**.

Your **first responsibility is NOT to implement the full backend**.

Your first responsibility is to **prepare and freeze the shared repository foundation and contracts so that the Simulation Engineer, AI/Decision Engineer, Backend/Integration Engineer, and Frontend Engineer can all begin working independently without breaking integration later**.

Do not change the architecture, add new product features, or redesign the project unless a concrete implementation blocker makes the existing contract impossible.

---

# 0. PROJECT CONTEXT — READ BEFORE TOUCHING THE REPO

## Project Name

**MOSAIC — Mobility Orchestration, Simulation & Adaptive Intervention Controller**

## Core Product

MOSAIC is an AI-powered urban mobility decision system.

When an urban traffic disruption occurs, MOSAIC:

1. Understands the current mobility state.
2. Predicts congestion 5/10/15 minutes ahead.
3. Predicts how congestion will propagate through connected roads.
4. Restricts expensive reasoning to the likely affected impact zone.
5. Generates 6–10 possible interventions.
6. Removes impossible interventions with cheap feasibility checks.
7. Uses an AI impact surrogate to estimate outcomes quickly.
8. Uses conservative Pareto pruning to remove clearly dominated plans.
9. Sends only the top 2–3 plans to SUMO.
10. Tests those plans under:
   - Expected conditions
   - Stress conditions
   - Route-guidance/compliance uncertainty
11. Computes robust network metrics.
12. Rejects plans violating hard safety or operational constraints.
13. Builds a final Pareto frontier of acceptable plans.
14. Applies current city policy requirements.
15. Chooses the **Minimum Robust Intervention**.
16. Produces an explainable recommendation for human approval.

The central concept is:

> **We don't just predict traffic. We predict the consequences of fixing it.**

The decision philosophy is:

> **Choose the smallest intervention that reliably solves the problem without creating another bottleneck elsewhere.**

---

# 1. LOCKED MOSAIC v4 ARCHITECTURE

Do not redesign this.

```text
REAL / SIMULATED MOBILITY INPUT
                │
                ▼
         MOBILITY STATE GRAPH
                │
        + State Confidence
                │
                ▼
       5 / 10 / 15 MIN FORECAST
                │
                ▼
         PROPAGATION ENGINE
                │
                ▼
        DYNAMIC IMPACT ZONE
                │
                ▼
         CANDIDATE GENERATOR
            6–10 actions
                │
     ┌──────────┼──────────┐
     ▼          ▼          ▼
   SIGNAL    SELECTIVE   TRANSIT
 ADJUSTMENT    ROUTE     PRIORITY
             GUIDANCE
     └──────────┼──────────┘
                │
                ▼
       FAST FEASIBILITY GATE
                │
     Capacity / Signal Safety /
       Operational Constraints
                │
                ▼
        REMOVE IMPOSSIBLE
                │
                ▼
        AI IMPACT SURROGATE
             XGBoost
                │
                ▼
       CONSERVATIVE ε-PARETO
             PRUNING
                │
                ▼
             TOP 2–3
                │
                ▼
       SUMO COUNTERFACTUAL
          VALIDATION
                │
    ┌───────────┼────────────┐
    ▼           ▼            ▼
 EXPECTED     STRESS    LOW-COMPLIANCE
    │           │            │
    └───────────┼────────────┘
                ▼
          ROBUST METRICS
                │
                ▼
         HARD SAFETY GATE
                │
                ▼
       FINAL PARETO FRONTIER
                │
                ▼
        POLICY CONSTRAINTS
                │
                ▼
      MINIMUM ROBUST INTERVENTION
                │
                ▼
           SAFE-TO-ACT
                │
                ▼
          HUMAN APPROVAL
                │
                ▼
        SHADOW / APPLY ACTION
                │
                ▼
        OBSERVE + RECALIBRATE
```

Pareto is an internal decision tool, **not the project's innovation and not the final selector**.

Pareto is used:

1. Before SUMO to conservatively remove clearly dominated plans.
2. After SUMO to expose genuine trade-offs between remaining safe plans.

When Pareto cannot select one solution, MOSAIC uses:

**Hard constraints → operational policy → robustness requirement → minimum intervention.**

Do not implement an arbitrary weighted-score selector.

---

# 2. LOCKED PRIMARY DEMO SCENARIOS

The MVP focuses on two scenarios.

## A. Railway Crossing

```text
Train approaching
      ↓
Predict gate closure
      ↓
Predict queue growth
      ↓
Predict congestion propagation
      ↓
Identify last useful diversion point
      ↓
Generate selective guidance/signal actions
      ↓
Gate opens
      ↓
Predict post-opening vehicle release wave
      ↓
Coordinate downstream signals
      ↓
Measure network recovery
```

The post-gate **release wave** is a signature scenario.

## B. Accident / Capacity Loss

```text
Accident
   ↓
Estimate capacity loss
   ↓
Model clearance-time uncertainty
   ↓
Predict queue growth
   ↓
Predict propagation
   ↓
Generate interventions
   ↓
Stress-test them
   ↓
Recommend minimum robust response
```

Do not implement camera vision or crash detection now.

The incident characteristics are supplied as input.

---

# 3. LOCKED TECHNOLOGY DIRECTION

The final project will use:

- **Python 3.11**
- **FastAPI**
- **Pydantic v2**
- **WebSockets**
- **SUMO**
- **TraCI**, with possible migration to `libsumo` for headless speed
- **OSMnx**
- **NetworkX**
- **XGBoost**
- **React**
- **TypeScript**
- **Vite**
- **MapLibre GL JS**

Hackathon persistence should remain simple:

- in-memory
- JSON
- optional SQLite

Do NOT introduce into the critical path:

- Kafka
- Redis
- Kubernetes
- InfluxDB
- complex authentication
- microservices
- RL infrastructure
- Docker orchestration
- PostgreSQL/PostGIS during this first task

PostgreSQL/PostGIS belongs only to the production roadmap.

---

# 4. TEAM ROLES

## Person 1 — Digital Twin / Traffic Simulation Engineer

Owns:

- SUMO
- TraCI/libsumo
- OSM network
- traffic demand
- traffic signals
- buses
- railway scenario
- accident scenario
- selective rerouting
- simulation metrics

Their fundamental contract is:

```text
CandidatePlan
      ↓
SUMO
      ↓
SimulationResult
```

---

## Person 2 — AI / Decision Intelligence Engineer

Owns:

- 5/10/15-minute traffic prediction
- congestion propagation
- impact-zone extraction
- candidate generation
- fast feasibility
- XGBoost intervention surrogate
- ε-Pareto pruning
- robustness evaluation
- final Pareto frontier
- Minimum Robust Intervention selection

Their broad contract is:

```text
MobilityState + Incident
          ↓
CandidatePlan[]
          ↓
PlanEstimate[]
          ↓
SimulationResult[]
          ↓
Recommendation
```

---

## Person 3 — YOU — Backend / Orchestration / Integration Lead

Owns:

- repository foundation
- canonical schemas
- API contracts
- WebSocket contracts
- object movement
- orchestration skeleton
- validation
- integration
- shared interface governance

You must freeze the contracts before the other engineers begin.

---

## Person 4 — Frontend / Product Engineer

Owns:

- React dashboard
- MapLibre map
- congestion visualization
- propagation visualization
- scenario controls
- candidate plans
- Pareto comparison
- Safe-to-Act result
- rejected-plan explanations
- baseline vs MOSAIC KPIs

They must be able to develop entirely from mock JSON files before SUMO or AI is ready.

---

# 5. YOUR IMMEDIATE GOAL

Create the repository foundation so that all four people can work independently.

The contracts must become the **single source of truth**.

The canonical repository structure should begin approximately as:

```text
mosaic/
│
├── contracts/
│   ├── __init__.py
│   ├── enums.py
│   ├── schemas.py
│   ├── CONTRACTS.md
│   ├── types.ts
│   │
│   └── examples/
│       ├── mobility_state.json
│       ├── incident.json
│       ├── candidate_plan.json
│       ├── plan_estimate.json
│       ├── simulation_result.json
│       └── recommendation.json
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api/
│   │   ├── websocket/
│   │   └── services/
│   │
│   └── tests/
│
├── simulation/
│   └── README.md
│
├── intelligence/
│   └── README.md
│
├── frontend/
│   └── README.md
│
├── docs/
│   ├── ARCHITECTURE_LOCK.md
│   └── TEAM_HANDOFF.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

If the repository already contains useful files, inspect it first and **adapt non-destructively**.

Do not erase existing user code without explicit necessity.

---

# 6. CONTRACT VERSION

Every major shared object must contain:

```json
{
  "schema_version": "1.0"
}
```

The initial contract is:

# `MOSAIC-CONTRACT-v1.0`

Treat this version as frozen once validation passes.

Do not casually rename fields later.

---

# 7. FREEZE THESE IDENTIFIERS

Use stable identifiers such as:

```text
incident_id
scenario_id
plan_id
simulation_id
edge_id
junction_id
vehicle_id
route_id
```

Never depend on phrases such as:

```text
"second plan"
"road three"
"that accident"
```

---

# 8. FREEZE UNITS

Use one unit system everywhere.

```text
Time               → seconds
Speed              → metres/second
Distance           → metres
Capacity           → vehicles/hour
Ratios             → 0.0–1.0
Confidence          → 0.0–1.0
Percent improvement→ percentage number only when explicitly named *_percent
Passenger counts   → integer estimate/count
Queues             → vehicles
```

Do not allow one module to use km/h while another assumes m/s.

---

# 9. FREEZE ENUMS

Create proper Python enums and equivalent TypeScript enums/string unions.

## IncidentType

```text
RAILWAY_CLOSURE
ACCIDENT
ROAD_CLOSURE
DEMAND_SURGE
WEATHER
EMERGENCY
```

Only `RAILWAY_CLOSURE` and `ACCIDENT` must be supported by the MVP.

The remaining values reserve future compatibility.

## IncidentSeverity

```text
LOW
MEDIUM
HIGH
CRITICAL
```

## FutureType

```text
EXPECTED
STRESS
LOW_COMPLIANCE
```

## RecommendationStatus

```text
SAFE_TO_ACT
REJECTED
NEEDS_REVIEW
INSUFFICIENT_CONFIDENCE
```

## OperationalPolicy

```text
BALANCED
TRANSIT_PRIORITY
EMERGENCY
```

Balanced is the default MVP policy.

Do not introduce arbitrary policy modes unless needed later.

---

# 10. FREEZE THE SIX DOMAIN OBJECTS

There are six canonical domain contracts.

---

## 10.1 MobilityState

Meaning:

> What does the mobility network look like right now?

Required conceptual structure:

```json
{
  "schema_version": "1.0",
  "timestamp_sec": 120,
  "scenario_id": "RAILWAY_001",

  "network": {
    "edges": [
      {
        "edge_id": "E12",
        "speed_mps": 7.4,
        "vehicle_count": 28,
        "queue_length_vehicles": 11,
        "capacity_vehicles_per_hour": 900,
        "occupancy_ratio": 0.72,
        "travel_time_sec": 84
      }
    ],

    "junctions": [
      {
        "junction_id": "J7",
        "pressure": 0.74,
        "signal_phase": "NS_GREEN",
        "phase_remaining_sec": 18,
        "max_wait_sec": 62
      }
    ]
  },

  "transit": [
    {
      "vehicle_id": "BUS_01",
      "route_id": "BUS_ROUTE_A",
      "passenger_count_estimate": 42,
      "delay_sec": 96
    }
  ],

  "state_confidence": 0.94
}
```

Validation requirements:

- `occupancy_ratio`: 0–1
- `state_confidence`: 0–1
- counts cannot be negative
- times cannot be negative
- capacities must be positive

Producer:

**Simulation**

Consumers:

**AI + Backend + Frontend**

---

## 10.2 Incident

Meaning:

> What disruption occurred?

Canonical shape:

```json
{
  "schema_version": "1.0",

  "incident_id": "INC_001",
  "scenario_id": "RAILWAY_001",

  "type": "RAILWAY_CLOSURE",
  "severity": "HIGH",

  "location": {
    "edge_id": "E12",
    "junction_id": "J7"
  },

  "start_time_sec": 180,

  "parameters": {
    "capacity_reduction_ratio": 1.0,
    "expected_duration_sec": 180,
    "duration_uncertainty_sec": 60,

    "lanes_blocked": null,

    "gate_closure_eta_sec": 70,
    "gate_reopen_eta_sec": 250
  },

  "operational_policy": "BALANCED"
}
```

For an accident, the same contract can contain:

```json
{
  "capacity_reduction_ratio": 0.6,
  "expected_duration_sec": 1800,
  "duration_uncertainty_sec": 600,
  "lanes_blocked": 2,
  "gate_closure_eta_sec": null,
  "gate_reopen_eta_sec": null
}
```

Keep the schema explicit and predictable.

Producer:

**Backend/UI scenario control**

Consumers:

**Simulation + AI + Backend**

---

## 10.3 CandidatePlan

Meaning:

> What exactly is MOSAIC proposing to change?

This is one of the most important contracts.

Canonical shape:

```json
{
  "schema_version": "1.0",

  "plan_id": "PLAN_C",
  "incident_id": "INC_001",

  "intervention_level": 3,

  "signal_actions": [
    {
      "junction_id": "J7",
      "phase": "NS_GREEN",
      "delta_green_sec": 8
    },
    {
      "junction_id": "J8",
      "phase": "NS_GREEN",
      "delta_green_sec": 4
    }
  ],

  "route_guidance": [
    {
      "from_edge": "E12",
      "alternate_route_id": "ALT_ROUTE_02",
      "target_diversion_ratio": 0.08
    }
  ],

  "transit_priority": [
    {
      "route_id": "BUS_ROUTE_A",
      "enabled": true
    }
  ]
}
```

Validation:

- diversion ratios 0–1
- intervention level bounded
- signal changes must contain stable junction IDs
- no negative priority duration/change where semantically impossible

Producer:

**AI**

Consumers:

**Simulation + Backend + Frontend**

---

## 10.4 PlanEstimate

Meaning:

> What does the fast AI surrogate predict will happen if this plan is used?

Canonical shape:

```json
{
  "schema_version": "1.0",

  "plan_id": "PLAN_C",

  "feasible": true,

  "feasibility_reasons": [],

  "predicted": {
    "person_delay_sec": 1420,
    "avg_travel_time_sec": 455,
    "avg_bus_delay_sec": 74,
    "max_queue_vehicles": 24,
    "spillback_risk": 0.08,
    "max_link_utilization": 0.83
  },

  "intervention": {
    "reroute_ratio": 0.08,
    "signal_change_count": 2,
    "transit_priority_count": 1
  },

  "surrogate_confidence": 0.88
}
```

This object is used for:

```text
Fast screening
      ↓
Conservative ε-Pareto pruning
      ↓
Top 2–3 candidates
```

Do NOT pretend this result is SUMO ground truth.

Producer:

**AI surrogate**

Consumers:

**AI + Backend + Frontend**

---

## 10.5 SimulationResult

Meaning:

> What happened when SUMO actually tested the candidate?

This must remain distinct from `PlanEstimate`.

Canonical shape:

```json
{
  "schema_version": "1.0",

  "simulation_id": "SIM_034",
  "plan_id": "PLAN_C",

  "future_type": "EXPECTED",

  "metrics": {
    "total_person_delay_sec": 1385,
    "avg_travel_time_sec": 441,
    "p95_travel_time_sec": 613,

    "avg_bus_delay_sec": 61,

    "max_queue_vehicles": 21,
    "spillback_events": 0,

    "network_throughput_vehicles": 814,

    "recovery_time_sec": 286,

    "route_guidance_ratio": 0.08,

    "max_side_road_wait_sec": 67,

    "max_link_utilization": 0.88
  },

  "constraints": {
    "signal_safe": true,
    "capacity_safe": true,
    "max_wait_safe": true,
    "transit_safe": true
  },

  "constraint_violations": [],

  "valid": true
}
```

Producer:

**Simulation**

Consumers:

**AI + Backend + Frontend**

---

## 10.6 Recommendation

Meaning:

> What does MOSAIC finally recommend to the operator?

Canonical shape:

```json
{
  "schema_version": "1.0",

  "incident_id": "INC_001",

  "recommended_plan_id": "PLAN_C",

  "status": "SAFE_TO_ACT",

  "operational_policy": "BALANCED",

  "robustness": {
    "passed_scenarios": 3,
    "tested_scenarios": 3,
    "score": 1.0
  },

  "expected_improvement": {
    "person_delay_percent": -16.4,
    "bus_delay_percent": -12.1,
    "max_queue_percent": -18.7
  },

  "intervention": {
    "reroute_ratio": 0.08,
    "signal_change_count": 2,
    "transit_priority_count": 1
  },

  "pareto_frontier_plan_ids": [
    "PLAN_C",
    "PLAN_F"
  ],

  "reasons": [
    "No downstream spillback detected",
    "Transit performance remains within policy limits",
    "Passed all tested uncertainty scenarios",
    "Smallest intervention among robust Pareto-optimal plans"
  ],

  "rejected_plans": [
    {
      "plan_id": "PLAN_B",
      "reason": "Alternate corridor exceeds safe capacity"
    }
  ]
}
```

`recommended_plan_id` must support null/None for:

```text
REJECTED
NEEDS_REVIEW
INSUFFICIENT_CONFIDENCE
```

Producer:

**AI decision engine**

Consumers:

**Backend + Frontend**

---

# 11. PRODUCER / CONSUMER TABLE

Put this exact ownership model into `CONTRACTS.md`.

| Object | Producer | Consumer |
|---|---|---|
| MobilityState | Simulation | AI + Backend + Frontend |
| Incident | Backend/UI | Simulation + AI |
| CandidatePlan | AI | Simulation + Backend + Frontend |
| PlanEstimate | AI surrogate | AI + Backend + Frontend |
| SimulationResult | Simulation | AI + Backend + Frontend |
| Recommendation | AI decision engine | Backend + Frontend |

---

# 12. CANONICAL DATA FLOW

Freeze and document:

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

The API shapes must remain stable even when:

```text
Mock Simulation → Real SUMO
Mock AI         → Real AI
```

---

# 13. PYDANTIC IMPLEMENTATION

Create canonical Pydantic v2 models.

Use:

- explicit nested models
- enums
- validation
- sensible field constraints
- `extra="forbid"` where practical so accidental schema drift fails loudly
- default list factories rather than mutable defaults
- clear docstrings

Do not duplicate domain models inside backend files.

The backend must import them from:

```text
contracts/
```

There must be exactly one Python source of truth.

---

# 14. TYPESCRIPT CONTRACT MIRROR

Create:

```text
contracts/types.ts
```

with matching TypeScript interfaces/types.

This exists so the frontend engineer can start immediately.

Do not initialize the full frontend application.

Do not build React components.

Only provide the canonical TypeScript representation of the frozen contracts.

Include a clear header:

```text
AUTO/SHARED CONTRACT REFERENCE
MOSAIC-CONTRACT-v1.0
Do not edit independently of contracts/schemas.py
```

For this hackathon, manual mirrored contracts are acceptable.

---

# 15. MOCK JSON EXAMPLES

Create one complete valid JSON example for every shared object.

```text
contracts/examples/
├── mobility_state.json
├── incident.json
├── candidate_plan.json
├── plan_estimate.json
├── simulation_result.json
└── recommendation.json
```

Make the examples describe one coherent railway scenario whenever possible.

This is essential because:

- Person 1 can develop SUMO from `candidate_plan.json`.
- Person 2 can develop AI from `mobility_state.json` + `incident.json`.
- Person 4 can develop UI from all six mock objects.
- Person 3 can test orchestration without waiting for anyone.

---

# 16. CONTRACT VALIDATION TESTS

Create tests that:

1. Load every example JSON file.
2. Validate it using its corresponding Pydantic model.
3. Fail if required fields are missing.
4. Fail on invalid enum values.
5. Fail on ratio values outside 0–1.
6. Fail on negative counts/times where invalid.
7. Confirm schema version is `1.0`.

We need a command such as:

```bash
pytest
```

to prove that the frozen examples satisfy the frozen contracts.

---

# 17. MINIMAL FASTAPI SKELETON

Create only enough backend infrastructure to prove that the contracts integrate.

Do NOT implement the full MOSAIC pipeline yet.

At minimum provide:

```text
GET /api/v1/health
GET /api/v1/contracts/version
```

Optional typed validation/mock endpoints are encouraged if clean, for example:

```text
POST /api/v1/contracts/validate/incident
POST /api/v1/contracts/validate/candidate-plan
```

They should simply prove Pydantic serialization/validation.

Do not build fake business logic that future engineers must remove.

---

# 18. WEBSOCKET EVENT ENVELOPE

The six objects remain the domain contracts.

For transport only, define a simple WebSocket event envelope such as:

```json
{
  "event_type": "MOBILITY_STATE",
  "payload": {}
}
```

Freeze event names for:

```text
MOBILITY_STATE
INCIDENT
CANDIDATE_PLAN
PLAN_ESTIMATE
SIMULATION_RESULT
RECOMMENDATION
```

Document the envelope separately.

Do not create a seventh competing domain model.

---

# 19. MODULE HANDOFF READMES

Create placeholder README files for the other teams.

## simulation/README.md

State clearly:

```text
INPUT:
CandidatePlan
Incident if required

OUTPUT:
MobilityState
SimulationResult
```

Person 1 must not redefine those structures.

---

## intelligence/README.md

State clearly:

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

Person 2 must not redefine those structures.

---

## frontend/README.md

State clearly that Person 4 should build against:

```text
contracts/types.ts
contracts/examples/*.json
```

and later replace mocks with backend/WebSocket data without changing UI types.

---

# 20. ARCHITECTURE LOCK DOCUMENT

Create:

```text
docs/ARCHITECTURE_LOCK.md
```

It must contain:

- MOSAIC v4 project definition
- the locked pipeline
- three defended technical innovations:
  1. Propagation-Aware Control
  2. Counterfactual Intervention Screening
  3. Minimum Robust Intervention
- two MVP scenarios
- primary intervention levers
- explicit non-goals
- rule that architecture changes require a genuine implementation blocker

The non-goals must include:

```text
No YOLO/CCTV implementation
No multi-agent RL
No blockchain
No generic chatbot
No autonomous city control
No full-city continuous microsimulation
No arbitrary weighted decision score
No complicated deployment infrastructure
```

---

# 21. CONTRACT GOVERNANCE DOCUMENT

Create:

```text
contracts/CONTRACTS.md
```

It must explain:

1. Contract version.
2. Six canonical objects.
3. Units.
4. Enums.
5. Required/optional fields.
6. Producer/consumer table.
7. Canonical data flow.
8. WebSocket envelope.
9. Change-control rule.

Use this rule:

> After `MOSAIC-CONTRACT-v1.0` is frozen, no shared field may be renamed, removed, have its unit changed, or have its semantics changed without explicit agreement from the integration lead and affected module owners.

Backward-compatible optional additions should still be documented.

---

# 22. TEAM HANDOFF DOCUMENT

Create:

```text
docs/TEAM_HANDOFF.md
```

It should give each person an immediately actionable starting point.

Example:

## Person 1

```text
Start from:
contracts/examples/candidate_plan.json

Goal:
Execute it in SUMO and emit SimulationResult.
```

## Person 2

```text
Start from:
mobility_state.json
incident.json

Goal:
Generate CandidatePlan and later Recommendation.
```

## Person 4

```text
Start from:
contracts/types.ts
contracts/examples/*.json

Goal:
Build UI entirely against mocks first.
```

## Person 3

```text
Maintain contract stability and later connect all modules.
```

---

# 23. ROOT README

Create a concise root README containing:

- project description
- hackathon objective
- architecture summary
- team ownership
- repository structure
- how to create Python environment
- how to install minimal backend dependencies
- how to run contract tests
- how to run FastAPI health endpoint
- warning that shared contracts are frozen

Do not write marketing fluff.

Make it useful to the team.

---

# 24. DEPENDENCY POLICY FOR THIS FIRST TASK

Install only what this locking task needs.

Likely:

```text
fastapi
uvicorn
pydantic
pytest
httpx
```

Do not add:

```text
sumo
osmnx
networkx
xgboost
pandas
numpy
React packages
MapLibre
```

unless required for a tiny contract-level reason.

The role-specific engineers will add their dependencies later.

We want the initial repo to remain lightweight.

---

# 25. GIT / SAFETY RULES

Before modifying anything:

1. Inspect the repository.
2. Check current files.
3. Check Git status.
4. Do not destroy existing user work.
5. Do not rewrite unrelated files.
6. Do not push to any remote.

The user will push manually after reviewing your work.

If the repo is already initialized with Git, keep its history.

At completion, suggest the commit message:

```text
chore: freeze MOSAIC v1 shared contracts and repo foundation
```

Do not push.

---

# 26. IMPLEMENTATION PHASES

Work in the following phases.

## Phase 0 — Repository Audit

- inspect repository
- inspect Git status
- identify existing files
- make non-destructive plan

Do not modify yet until the repository structure is understood.

---

## Phase 1 — Repository Scaffold

Create only the missing foundational directories/files.

Do not add role-specific implementation.

---

## Phase 2 — Canonical Contract Models

Implement:

- enums
- nested Pydantic models
- six top-level models
- validations
- schema versioning

---

## Phase 3 — Examples + TypeScript Mirror

Implement:

- six JSON examples
- `types.ts`
- coherent field names and units

---

## Phase 4 — Contract Tests

Validate every example and important constraint.

All tests must pass.

---

## Phase 5 — FastAPI Integration Skeleton

Implement:

- application startup
- health endpoint
- contract version endpoint
- minimal typed validation if useful
- WebSocket event envelope definition

No business logic.

---

## Phase 6 — Documentation & Team Handoff

Complete:

- root README
- `CONTRACTS.md`
- `ARCHITECTURE_LOCK.md`
- `TEAM_HANDOFF.md`
- role READMEs

---

## Phase 7 — Final Verification

Run the project locally.

Verify:

```text
Python imports succeed
pytest passes
FastAPI starts
health endpoint returns successfully
OpenAPI generation succeeds
example files validate
TypeScript contract mirror is structurally consistent
no role-specific implementation has leaked in
```

---

# 27. DEFINITION OF DONE

Do not tell me this task is finished until all of these are true:

- [ ] Repository structure exists.
- [ ] `MOSAIC-CONTRACT-v1.0` is documented.
- [ ] Six canonical Pydantic objects exist.
- [ ] Shared enums are frozen.
- [ ] Units are documented.
- [ ] Every contract has one valid JSON example.
- [ ] JSON examples validate automatically.
- [ ] TypeScript contract mirror exists.
- [ ] Producer/consumer ownership is documented.
- [ ] Canonical data flow is documented.
- [ ] Minimal FastAPI app starts.
- [ ] Health endpoint works.
- [ ] Contract version endpoint works.
- [ ] Tests pass.
- [ ] Simulation engineer has a clear handoff.
- [ ] AI engineer has a clear handoff.
- [ ] Frontend engineer has a clear handoff.
- [ ] No full AI/SUMO/frontend implementation has been attempted.
- [ ] No remote push has been performed.

---

# 28. IMPORTANT ENGINEERING BEHAVIOR

Do not blindly execute the whole job without checking your work.

At the end of each phase:

1. inspect the files created,
2. run relevant validation/tests,
3. fix problems immediately,
4. then continue.

Prefer readable, boring, explicit code over clever abstractions.

This is a hackathon integration contract.

Reliability matters more than architectural elegance.

---

# 29. DO NOT CHANGE THESE PRODUCT PRINCIPLES

MOSAIC is not:

- an AI traffic-light timer,
- a navigation application,
- a giant smart-city platform,
- an RL experiment,
- a chatbot,
- a full autonomous traffic controller.

MOSAIC is:

> **A propagation-aware urban mobility decision system that tests candidate interventions before acting and selects the minimum robust intervention that resolves disruption without creating unacceptable downstream harm.**

The six shared objects exist specifically to keep that pipeline modular.

---

# 30. YOUR FINAL RESPONSE TO ME AFTER IMPLEMENTATION

Once you finish, do not merely say “done.”

Return:

## 1. What you found

Brief repository audit.

## 2. What you created

Concise tree of added/modified files.

## 3. Contract freeze

Confirm:

```text
MOSAIC-CONTRACT-v1.0
```

and list the six objects.

## 4. Validation

Show:

- test command
- result
- backend startup result
- health endpoint result

## 5. Handoff readiness

State separately whether:

```text
Person 1 — READY / BLOCKED
Person 2 — READY / BLOCKED
Person 4 — READY / BLOCKED
```

and explain any blocker.

## 6. Git status

Show what is modified/untracked.

## 7. Suggested commit

```text
chore: freeze MOSAIC v1 shared contracts and repo foundation
```

## 8. STOP

Do not begin Person 1, Person 2, or Person 4 implementation.

Do not push.

Wait for the user's review.

---

# START NOW

Begin with **Phase 0 — Repository Audit**.

Inspect the repository first, then execute the phases sequentially.

Do not redesign MOSAIC v4.

Do not add new features.

Your job right now is to make the repository **safe for four people to start working in parallel**.