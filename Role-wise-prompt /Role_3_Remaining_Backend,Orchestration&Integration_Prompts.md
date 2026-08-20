# ROLE 3 — BACKEND, ORCHESTRATION & INTEGRATION LEAD
## Remaining Work After Contract Freeze

Use these prompts **after the initial Role 3 repository/contract-locking task has been completed**.

Do not run everything at once.

Run sequentially:

```text
PROMPT 1
Re-Audit Frozen Repo + Backend Foundation
        ↓
PROMPT 2
Typed Backend State + REST API
        ↓
PROMPT 3
WebSocket Event System
        ↓
PROMPT 4
Simulation Adapter + Role 1 Integration
        ↓
PROMPT 5
Intelligence Adapter + Role 2 Integration
        ↓
PROMPT 6
Complete MOSAIC Workflow Orchestrator
        ↓
PROMPT 7
Approval / Shadow / Recovery + Reliability
        ↓
PROMPT 8
Four-Team Integration + Acceptance Testing + Handoff
```

---

# ROLE 3'S FINAL RESPONSIBILITY

Role 3 owns the path:

```text
Frontend
   │
   ▼
Backend
   │
   ▼
Scenario / Incident
   │
   ▼
Role 1 → MobilityState
   │
   ▼
Role 2 → Forecast / Plans / Estimates
   │
   ▼
Role 1 → Counterfactual SimulationResults
   │
   ▼
Role 2 → Recommendation
   │
   ▼
Backend
   │
   ▼
Frontend
   │
   ▼
Human Approval
```

Role 3 does not decide traffic policy.

Role 3 makes sure all the modules can **actually execute this loop together**.

---

# PROMPT 1 — RE-AUDIT THE FROZEN REPOSITORY & PREPARE BACKEND FOUNDATION

Continue as **Role 3 — Backend, Orchestration & Integration Lead**.

The initial repository foundation and:

```text
MOSAIC-CONTRACT-v1.0
```

have already been frozen.

Do not repeat the contract-design task.

Your job now is to verify the frozen foundation and begin the real backend implementation.

---

## STEP 1 — AUDIT BEFORE MODIFYING

Inspect:

```text
git status

contracts/
contracts/schemas.py
contracts/enums.py
contracts/types.ts
contracts/examples/
contracts/CONTRACTS.md

docs/ARCHITECTURE_LOCK.md
docs/TEAM_HANDOFF.md

backend/
simulation/
intelligence/
frontend/
```

Check whether Roles 1, 2, or 4 have already added code.

Do not modify their implementation directories unless an integration-specific change is required.

---

# STEP 2 — VERIFY CONTRACT HEALTH

Run the existing contract tests.

Confirm:

```text
MobilityState
Incident
CandidatePlan
PlanEstimate
SimulationResult
Recommendation
```

still validate.

If another role has modified the frozen contract without agreement:

do not silently adapt around it.

Report the mismatch.

---

# STEP 3 — BACKEND STRUCTURE

Prepare/adapt the backend toward:

```text
backend/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   ├── scenarios.py
│   │   ├── analysis.py
│   │   ├── recommendations.py
│   │   └── control.py
│   │
│   ├── websocket/
│   │   ├── __init__.py
│   │   ├── manager.py
│   │   └── events.py
│   │
│   ├── orchestration/
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── workflow.py
│   │   └── state_machine.py
│   │
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── simulation.py
│   │   └── intelligence.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── state_store.py
│   │   ├── benchmark_store.py
│   │   └── approval.py
│   │
│   ├── internal/
│   │   ├── __init__.py
│   │   └── models.py
│   │
│   └── config.py
│
└── tests/
```

Do not create unnecessary layers if equivalent files already exist.

---

# STEP 4 — ROLE 3 INTERNAL MODELS

The six shared domain objects remain frozen.

Role 3 may create internal objects such as:

```text
WorkflowState
AnalysisRun
ScenarioSession
WebSocketEnvelope
ApprovalRecord
ModuleHealth
```

These must live under backend/internal or orchestration.

They must NOT compete with shared contracts.

---

# STEP 5 — CONFIGURATION

Centralize configuration such as:

```text
backend host
backend port
CORS origins
mock/live adapter mode
simulation timeout
AI timeout
WebSocket heartbeat
log level
```

Use environment variables with safe defaults.

Do not commit secrets.

---

# STEP 6 — BACKEND DOCTOR

Provide a command or endpoint capable of checking:

```text
Contracts OK
Backend OK
Simulation adapter status
Intelligence adapter status
Frontend connection readiness
```

Simulation/AI can initially show:

```text
MOCK
NOT_CONNECTED
```

rather than failure.

---

# COMPLETION CHECKLIST

- [ ] Frozen contracts still validate.
- [ ] Existing role code inspected.
- [ ] Backend folder cleanly structured.
- [ ] Internal models separated from shared models.
- [ ] Config centralized.
- [ ] Existing health endpoint preserved.
- [ ] Backend starts.
- [ ] No AI logic implemented.
- [ ] No SUMO logic implemented.
- [ ] No frontend code implemented.

Report and STOP.

---

# PROMPT 2 — TYPED STATE STORE & REST API FOUNDATION

Continue as Role 3.

Backend foundation is clean.

Now implement the typed application state and REST API used by Role 4.

---

# PART A — IN-MEMORY HACKATHON STATE STORE

Implement:

```text
services/state_store.py
```

The MVP does NOT need PostgreSQL.

Store current:

```text
MobilityState | None
Incident | None

CandidatePlan[]
PlanEstimate[]
SimulationResult[]

Recommendation | None

workflow state
current scenario ID
current run ID
selected/approved plan
```

Use safe synchronization if multiple async requests/WebSocket updates can touch state.

Do not store hidden duplicate representations of shared objects.

---

# PART B — WORKFLOW STATE

Create an internal enum such as:

```text
IDLE
INCIDENT_ACTIVE
ANALYZING
PLANS_READY
SIMULATING
DECIDING
RECOMMENDATION_READY
AWAITING_APPROVAL
APPROVED
APPLYING
MONITORING
COMPLETED
FAILED
```

This is an internal orchestration state.

It is NOT a replacement for `RecommendationStatus`.

---

# PART C — CORE REST ENDPOINTS

Inspect existing routes first.

Implement/adapt a small API surface such as:

```text
GET  /api/v1/health
GET  /api/v1/contracts/version
GET  /api/v1/state
```

Scenario operations:

```text
POST /api/v1/scenarios/incident
POST /api/v1/scenarios/reset
```

Analysis:

```text
POST /api/v1/analysis/start
GET  /api/v1/analysis/status
```

Recommendation:

```text
GET /api/v1/recommendation
```

Human control:

```text
POST /api/v1/control/approve
POST /api/v1/control/reject
```

Do not create dozens of endpoints.

If the existing API has a cleaner equivalent structure, preserve it.

---

# PART D — INCIDENT CREATION

Incoming scenario requests must result in canonical:

```text
Incident
```

validation.

Do not allow arbitrary dictionaries to enter orchestration.

Invalid incidents should return clear validation errors.

---

# PART E — RESET

Reset must cleanly clear:

```text
Incident
plans
estimates
simulation results
recommendation
approval
workflow
```

without requiring backend restart.

Role 1 may later also need a simulator reset call.

That integration comes later.

---

# PART F — RESPONSE MODELS

All endpoints returning frozen objects must use canonical Pydantic models.

Do not define API-only copies.

---

# PART G — TESTS

Test:

- [ ] state starts empty,
- [ ] incident can be created,
- [ ] invalid incident rejected,
- [ ] state endpoint returns current objects,
- [ ] reset clears run state,
- [ ] workflow state changes correctly,
- [ ] Recommendation remains null until available.

Then STOP.

---

# PROMPT 3 — WEBSOCKET EVENT SYSTEM & REAL-TIME STREAM

Continue as Role 3.

REST/state store work.

Now implement MOSAIC's real-time event stream.

Frontend should not poll constantly.

---

# PART A — FROZEN EVENT TYPES

Use the transport envelope already frozen by Role 3.

Expected event types:

```text
MOBILITY_STATE
INCIDENT
CANDIDATE_PLAN
PLAN_ESTIMATE
SIMULATION_RESULT
RECOMMENDATION
```

You may add backend-only workflow events if needed, such as:

```text
WORKFLOW_STATUS
MODULE_STATUS
ERROR
```

but do NOT modify the six shared domain objects.

---

# PART B — EVENT ENVELOPE

Use a clear transport shape, conceptually:

```json
{
  "event_type": "MOBILITY_STATE",
  "timestamp_sec": 123,
  "payload": {}
}
```

If the original frozen envelope differs, use the repository version.

---

# PART C — CONNECTION MANAGER

Implement:

```text
websocket/manager.py
```

Support:

```text
connect
disconnect
broadcast
heartbeat if useful
```

One failed frontend connection must not crash the backend.

---

# PART D — BROADCAST DOMAIN OBJECTS

Whenever state changes, provide helper functions:

```text
publish_mobility_state(...)
publish_incident(...)
publish_candidate_plan(...)
publish_plan_estimate(...)
publish_simulation_result(...)
publish_recommendation(...)
publish_workflow_status(...)
```

Serialize through canonical models.

---

# PART E — HIGH-FREQUENCY MOBILITY STATE

Role 1 may produce frequent updates.

Do not necessarily broadcast every SUMO timestep.

Support configurable UI update frequency.

Example:

```text
simulation may run at fine timestep
frontend receives state every 250–1000 ms
```

Do not hardcode without configuration.

---

# PART F — REPLAY INITIAL STATE

When frontend reconnects, it should be able to obtain current state immediately.

Either:

```text
GET /api/v1/state
```

or send a snapshot after WebSocket connect.

Document the behavior.

---

# PART G — TESTS

Verify:

- [ ] frontend client connects,
- [ ] multiple clients work,
- [ ] domain event serializes,
- [ ] disconnect handled,
- [ ] reconnect handled,
- [ ] malformed frontend message cannot crash server,
- [ ] high-frequency broadcast remains stable.

Then STOP.

---

# PROMPT 4 — ROLE 1 SIMULATION ADAPTER & DIGITAL-TWIN INTEGRATION

Continue as Role 3.

The backend and WebSocket layer work.

Now integrate the Simulation Engineer through a clean adapter.

---

# IMPORTANT BOUNDARY

Role 1 owns:

```text
SUMO
TraCI/libsumo
simulation scenarios
signals
route guidance
bus priority
metrics
```

Role 3 must NOT import or rewrite internal SUMO logic directly throughout the backend.

All Simulation access goes through:

```text
adapters/simulation.py
```

---

# PART A — DEFINE SIMULATION ADAPTER INTERFACE

Conceptually support:

```python
get_mobility_state(...) -> MobilityState

run_counterfactual(
    incident,
    candidate_plan,
    future_type,
    seed
) -> SimulationResult

run_counterfactual_batch(...) -> list[SimulationResult]

reset_simulation(...)

apply_plan(...)  # only if Role 1 exposes safe application
```

Use the actual Role 1 handoff/API.

Do not force Role 1 to redesign already-working interfaces.

---

# PART B — MOCK SIMULATION ADAPTER

If Role 1 is unavailable during development:

implement:

```text
MockSimulationAdapter
```

using:

```text
contracts/examples/
backend test fixtures
```

The orchestration system must work end-to-end in mock mode.

Clearly label it.

---

# PART C — LIVE SIMULATION ADAPTER

Integrate the actual Role 1 entry points.

Do not bypass canonical contracts.

Validate:

```text
MobilityState
SimulationResult
```

at the adapter boundary.

---

# PART D — CURRENT STATE STREAM

Create a background/task mechanism that obtains:

```text
MobilityState
```

from Role 1 during a running scenario.

Update state store.

Broadcast over WebSocket.

Do not block the FastAPI event loop with long synchronous simulation calls.

Use:

```text
async task
thread executor
or process-safe wrapper
```

according to the actual Role 1 implementation.

---

# PART E — COUNTERFACTUAL TIMEOUTS

Simulation cannot hang the whole backend.

Support:

```text
per-run timeout
batch timeout
cancellation
```

If one simulation fails:

do not fabricate a `SimulationResult`.

Report workflow failure or partial result clearly.

---

# PART F — FUTURE TYPES

Support exactly the frozen:

```text
EXPECTED
STRESS
LOW_COMPLIANCE
```

Role 3 simply passes these through.

Do not implement their traffic semantics.

Role 1 owns that.

---

# PART G — TESTS

Using both mock and live adapter where possible:

- [ ] MobilityState received.
- [ ] SimulationResult received.
- [ ] Contract validation succeeds.
- [ ] batch works.
- [ ] timeout works.
- [ ] failure propagates safely.
- [ ] reset works.
- [ ] backend remains responsive during simulation.

Then STOP.

---

# PROMPT 5 — ROLE 2 INTELLIGENCE ADAPTER & DECISION INTEGRATION

Continue as Role 3.

Role 1 is integrated.

Now integrate Role 2 through a clean intelligence adapter.

---

# IMPORTANT BOUNDARY

Role 2 owns:

```text
forecasting
propagation
impact zone
candidate generation
fast feasibility
XGBoost surrogate
Pareto pruning
robustness
final Pareto
minimum robust intervention
Recommendation
```

Role 3 must NOT recreate those algorithms.

---

# PART A — INTELLIGENCE ADAPTER

Implement:

```text
adapters/intelligence.py
```

Conceptually expose:

```python
generate_and_screen_plans(
    mobility_state,
    incident
)
```

returning enough information for orchestration:

```text
CandidatePlan[]
PlanEstimate[]
```

and later:

```python
recommend(
    mobility_state,
    incident,
    candidate_plans,
    simulation_results,
    baseline_results
) -> Recommendation
```

Use Role 2's actual public interface.

---

# PART B — MOCK INTELLIGENCE ADAPTER

If Role 2 is unavailable:

implement deterministic mock behavior using frozen examples.

Never mix mock AI results into live mode without clear configuration.

---

# PART C — PRE-SUMO FLOW

When Role 2 returns plans:

store:

```text
CandidatePlan[]
PlanEstimate[]
```

broadcast them.

Role 3 should not modify their ranking or Pareto decisions.

---

# PART D — FINALIST IDENTIFICATION

Role 2 should identify the final 2–3 plans intended for SUMO.

Role 3 simply passes those to Role 1.

If Role 2's API separates:

```text
all plans
selected finalists
```

preserve that.

Do not guess based on frontend order.

---

# PART E — POST-SUMO FLOW

After receiving:

```text
SimulationResult[]
```

invoke Role 2 final decision logic.

Receive:

```text
Recommendation
```

validate it.

Store it.

Broadcast it.

---

# PART F — TIMEOUT / FAILURE

Add:

```text
AI timeout
missing model fallback behavior
invalid output detection
```

Role 2 may internally use fallback logic.

Role 3 should treat valid canonical output as authoritative.

If Role 2 crashes or emits invalid data:

do not produce a fake recommendation.

Transition to:

```text
FAILED
or
NEEDS_REVIEW
```

according to existing design.

---

# TESTS

- [ ] AI adapter accepts MobilityState.
- [ ] AI adapter accepts Incident.
- [ ] CandidatePlans validate.
- [ ] PlanEstimates validate.
- [ ] finalists available.
- [ ] Recommendation validates.
- [ ] mock mode works.
- [ ] live mode works if Role 2 available.
- [ ] invalid AI output rejected cleanly.

Then STOP.

---

# PROMPT 6 — COMPLETE END-TO-END MOSAIC WORKFLOW ORCHESTRATOR

Continue as Role 3.

Role 1 and Role 2 adapters work.

Now implement the actual MOSAIC orchestration engine.

This is Role 3's core responsibility.

---

# FINAL WORKFLOW

Implement:

```text
orchestration/engine.py
orchestration/workflow.py
orchestration/state_machine.py
```

The real flow is:

```text
1. INCIDENT CREATED
        ↓
2. OBTAIN MOBILITY STATE
        ↓
3. AI PRE-ANALYSIS
   Forecast
   Propagation
   Impact zone
   Candidate generation
   Fast feasibility
   Surrogate
   ε-Pareto
        ↓
4. RECEIVE TOP 2–3 PLANS
        ↓
5. GENERATE / OBTAIN BASELINE
        ↓
6. RUN SUMO COUNTERFACTUALS
        ↓
   EXPECTED
   STRESS
   LOW_COMPLIANCE
        ↓
7. COLLECT SimulationResult[]
        ↓
8. AI FINAL DECISION
   Robustness
   Safety
   Final Pareto
   Policy
   Minimum intervention
        ↓
9. Recommendation
        ↓
10. HUMAN APPROVAL
```

---

# PART A — ANALYSIS RUN ID

Every workflow execution should have an internal stable:

```text
run_id
```

Do not rely only on Incident ID.

One incident may be re-analyzed.

---

# PART B — IDEMPOTENCY

Calling:

```text
start analysis
```

twice accidentally must not launch duplicate uncontrolled simulations.

Implement run guards.

---

# PART C — BASELINE

Every intervention benchmark needs the comparable do-nothing baseline.

Use Role 1's established baseline mechanism.

Preserve:

```text
same seed
same demand
same incident
```

Role 3 coordinates this.

Role 3 does not calculate baseline metrics itself.

---

# PART D — SIMULATION MATRIX

For finalists:

```text
2–3 plans
×
EXPECTED / STRESS / LOW_COMPLIANCE
```

Create the required simulation requests.

Do not run:

```text
T+5
T+10
T+15
```

as independent simulations solely because forecasting has three horizons.

Role 1 handles trajectory snapshots.

---

# PART E — PROGRESS EVENTS

Broadcast meaningful workflow updates:

```text
ANALYZING

8 PLANS GENERATED

5 REMOVED DURING FAST SCREENING

3 SENT TO DIGITAL TWIN

PLAN_C EXPECTED COMPLETE

PLAN_C STRESS RUNNING

DECIDING

RECOMMENDATION READY
```

Do not fabricate counts.

Use actual Role 2/Role 1 outputs.

This directly powers Role 4's demo UI.

---

# PART F — PARTIAL FAILURES

Example:

```text
PLAN_C EXPECTED ✅
PLAN_C STRESS ✅
PLAN_C LOW_COMPLIANCE ❌ simulator crash
```

Do not silently pretend robustness is 2/3.

Role 2 must see incomplete results and decide whether this means:

```text
NEEDS_REVIEW
```

or another safe outcome.

---

# PART G — CANCELLATION / RESET

A reset during analysis must stop or invalidate the current workflow safely.

Old run results must not leak into the next scenario.

Use `run_id` checking.

---

# PART H — TEST WITH MOCKS FIRST

Before live integration, prove the full loop using:

```text
MockSimulationAdapter
MockIntelligenceAdapter
```

Then switch each adapter independently to live.

---

# REQUIRED END-TO-END TEST

One railway workflow must produce:

```text
Incident
MobilityState
CandidatePlans
PlanEstimates
SimulationResults
Recommendation
```

with all objects validated.

Then STOP.

---

# PROMPT 7 — HUMAN APPROVAL, SHADOW MODE, FAIL-SAFE RECOVERY & OBSERVABILITY

Continue as Role 3.

End-to-end analysis works.

Now make MOSAIC credible as a production-style decision-support system.

---

# PART A — HUMAN APPROVAL

Recommendation does NOT immediately control infrastructure.

Workflow:

```text
Recommendation
      ↓
AWAITING_APPROVAL
      │
 ┌────┴────┐
 ▼         ▼
APPROVE   REJECT
```

Create typed approval actions.

Store:

```text
run_id
recommended_plan_id
decision
timestamp
optional operator note
```

Do not modify Recommendation contract merely to store approval.

Use internal `ApprovalRecord`.

---

# PART B — SHADOW MODE

Default hackathon live mode should support:

```text
SHADOW
```

Meaning:

> MOSAIC shows what it would recommend/apply, without requiring physical infrastructure access.

If Role 1 supports applying the plan inside SUMO:

after approval, apply it **inside the simulation**.

Do not imply real traffic lights were controlled.

---

# PART C — APPLY FLOW

Conceptually:

```text
SAFE_TO_ACT Recommendation
        ↓
Human approves
        ↓
Role 3 validates plan ID
        ↓
Role 1 applies CandidatePlan in simulator
        ↓
monitor outcome
```

Do not let frontend send an arbitrary new CandidatePlan for execution.

Approval references an already evaluated plan.

---

# PART D — REJECTION

If operator rejects:

```text
workflow → COMPLETED / REJECTED_BY_OPERATOR
```

using an internal state if necessary.

Do not mutate the AI Recommendation status.

The recommendation and human decision are separate facts.

---

# PART E — OBSERVATION

After applying in SUMO:

collect new `MobilityState`.

If Role 1 provides outcome monitoring:

store comparison:

```text
predicted
vs
observed
```

This is for demo/roadmap.

Do not implement online ML retraining here.

---

# PART F — FAIL-SAFE

Handle:

```text
Role 1 unavailable
Role 2 unavailable
WebSocket disconnected
analysis timeout
simulator crash
AI exception
invalid recommendation
frontend reconnect
```

The backend must remain alive.

---

# PART G — LOGGING

Use structured logs containing:

```text
run_id
incident_id
plan_id where relevant
workflow phase
module
duration
error
```

Do not log enormous MobilityState objects every timestep.

---

# PART H — MODULE HEALTH

Expose useful health status:

```text
Backend        OK
Simulation     OK / MOCK / DOWN
Intelligence   OK / MOCK / DOWN
WebSocket      OK
```

This is useful during the hackathon.

---

# PART I — TIMING METRICS

Measure:

```text
AI pre-analysis latency
SUMO evaluation latency
AI final-decision latency
total workflow latency
```

Do not invent performance.

---

# COMPLETION CHECKLIST

- [ ] Human approval required.
- [ ] Arbitrary untested plan cannot be approved.
- [ ] Operator reject works.
- [ ] Shadow mode works.
- [ ] Simulation application works if available.
- [ ] Monitoring works.
- [ ] Module failures handled.
- [ ] Structured logs exist.
- [ ] Health status exists.
- [ ] Workflow timings measured.

Then STOP.

---

# PROMPT 8 — FOUR-TEAM INTEGRATION, ACCEPTANCE TESTING & FINAL ROLE 3 HANDOFF

Continue as Role 3.

This is the final integration phase.

Do NOT add product features.

Your task is to merge all four roles into one reliable hackathon system.

---

# PART A — AUDIT ALL ROLE HANDOFFS

Read:

```text
simulation/ROLE1_HANDOFF.md
intelligence/ROLE2_HANDOFF.md
frontend/ROLE4_HANDOFF.md
```

and Role 3's existing docs.

Do not integrate by guessing.

---

# PART B — VERIFY SHARED CONTRACTS HAVE NOT DRIFTED

Run frozen contract tests.

Confirm:

```text
MOSAIC-CONTRACT-v1.0
```

remains valid.

Check Python and TypeScript representations.

---

# PART C — LIVE ADAPTER CHECK

Verify:

```text
Role 1 live adapter
Role 2 live adapter
```

with real module imports/functions.

Mock mode must remain available.

---

# PART D — FRONTEND INTEGRATION

Verify Role 4 can:

```text
connect REST
connect WebSocket
create incident
reset scenario
start analysis
receive MobilityState
receive CandidatePlans
receive PlanEstimates
receive SimulationResults
receive Recommendation
approve/reject
```

Use Role 4's actual API service, not manual browser calls only.

---

# PART E — FINAL RAILWAY ACCEPTANCE TEST

Run the complete signature flow:

```text
1. Start clean baseline.

2. Trigger railway incident.

3. MobilityState updates.

4. Queue builds.

5. Role 2 predicts propagation.

6. Candidate plans generated.

7. Fast screening/Pareto occurs.

8. Top 2–3 selected.

9. Role 1 executes:
   EXPECTED
   STRESS
   LOW_COMPLIANCE

10. Results return.

11. Role 2 generates Recommendation.

12. Frontend displays:
    harmful-plan rejection
    Pareto trade-off
    minimum robust plan

13. Human approves.

14. Plan applied in SUMO/shadow mode.

15. Gate reopens.

16. Release wave visible.

17. Network recovery displayed.
```

Do not declare integration complete unless this works.

---

# PART F — FINAL ACCIDENT ACCEPTANCE TEST

Run:

```text
Accident
 ↓
capacity loss
 ↓
propagation
 ↓
plans
 ↓
counterfactuals
 ↓
Recommendation
```

One railway demo is primary.

Accident must still function as secondary proof.

---

# PART G — FAILURE DEMO TESTS

Test intentionally:

```text
Role 2 unavailable
Role 1 timeout
frontend disconnect
malformed incident
no safe plan
low confidence
```

The system must fail safely.

---

# PART H — MOCK FALLBACK

Confirm an explicit full-demo fallback exists.

Example:

```text
MOSAIC_MODE=mock
```

or project equivalent.

It should allow:

```text
UI
+
backend workflow
+
contract-shaped scenario replay
```

without pretending it is live simulation/AI.

Document it.

---

# PART I — STARTUP SCRIPT

Create a simple developer startup procedure.

Ideal:

```text
1 command for backend
1 command for frontend
```

Role 1/Role 2 should either run in-process or have clearly documented startup steps.

Do not create complicated container orchestration now.

---

# PART J — FINAL INTEGRATION README

Create:

```text
docs/INTEGRATION_RUNBOOK.md
```

Include:

```text
prerequisites
start order
environment variables
commands
health check
railway demo steps
accident demo steps
mock fallback
known limitations
troubleshooting
```

---

# PART K — FINAL ROLE 3 HANDOFF

Create:

```text
backend/ROLE3_HANDOFF.md
```

It must contain:

# Role

```text
Backend / Orchestration / Integration Lead
```

# Contracts

```text
MOSAIC-CONTRACT-v1.0
```

# Responsibilities implemented

```text
REST
WebSocket
state
simulation adapter
intelligence adapter
workflow
approval
failure recovery
health
logging
```

# Live integration status

```text
Simulation: READY / BLOCKED
Intelligence: READY / BLOCKED
Frontend: READY / BLOCKED
```

# Full demo status

```text
Railway: PASS / FAIL
Accident: PASS / FAIL
```

# Mock fallback

Exact command.

# Performance

Real measured:

```text
analysis preparation
simulation batch
final decision
end-to-end
```

# Known limitations

Be explicit.

---

# FINAL ROLE 3 DEFINITION OF DONE

Role 3 is complete only when:

- [ ] MOSAIC-CONTRACT-v1.0 remains intact.
- [ ] FastAPI starts.
- [ ] REST API works.
- [ ] WebSocket works.
- [ ] State store works.
- [ ] Reset works.
- [ ] Workflow state machine works.
- [ ] Simulation adapter works.
- [ ] Intelligence adapter works.
- [ ] Mock simulation mode works.
- [ ] Mock intelligence mode works.
- [ ] Live Role 1 integration works.
- [ ] Live Role 2 integration works.
- [ ] Role 4 receives all required events.
- [ ] Railway incident can be triggered.
- [ ] MobilityState streams.
- [ ] AI plans appear.
- [ ] Plan estimates appear.
- [ ] Top finalists reach SUMO.
- [ ] Expected future runs.
- [ ] Stress future runs.
- [ ] Low-compliance future runs.
- [ ] SimulationResults return.
- [ ] Recommendation returns.
- [ ] Harmful plan rejection reaches frontend.
- [ ] Human approval works.
- [ ] Untested plan cannot be executed.
- [ ] Shadow/apply flow works.
- [ ] Railway release-wave demo works.
- [ ] Accident demo works.
- [ ] Module failure handled safely.
- [ ] Frontend reconnect works.
- [ ] Contract tests pass.
- [ ] Backend tests pass.
- [ ] End-to-end acceptance test passes.
- [ ] Mock fallback works.
- [ ] Integration runbook exists.
- [ ] Role 3 handoff exists.

---

# STRICT ROLE 3 NON-GOALS

Do NOT implement:

```text
SUMO traffic physics
signal-control algorithms
route-guidance algorithms
XGBoost models
forecasting
propagation mathematics
Pareto algorithms
minimum-intervention mathematics
React components
MapLibre rendering
computer vision
multi-agent RL
LLM traffic control
complex production database
Kafka
Kubernetes
```

If another role is unavailable, create a **contract-valid mock adapter**.

Do not absorb the missing role's actual business logic.

---

# ROLE 3 ENGINEERING PRINCIPLES

## 1. Contracts are authority

```text
No module speaks arbitrary dictionaries.
```

All cross-role boundaries use frozen typed objects.

---

## 2. Adapters isolate teammates

Backend talks to:

```text
SimulationAdapter
IntelligenceAdapter
```

not to their internal implementation details.

---

## 3. Mock-first integration

The orchestration pipeline must work before Roles 1 and 2 are finished.

Then:

```text
MockSimulation → LiveSimulation
MockAI → LiveAI
```

without rewriting orchestration.

---

## 4. Never fake successful analysis

If:

```text
SUMO crashes
AI fails
result invalid
```

do not fabricate output.

Expose the failure safely.

---

## 5. Human remains in the loop

```text
Recommendation ≠ execution.
```

Execution requires explicit approval.

---

## 6. Every workflow has an ID

This prevents stale results from one scenario leaking into another.

---

## 7. Backend owns process, not intelligence

Role 3 determines:

```text
when each module runs
```

Role 2 determines:

```text
what plan is intelligent
```

Role 1 determines:

```text
what happens in simulation
```

---

# FINAL ROLE 3 SYSTEM BOUNDARY

At completion, Role 3 should make this call chain real:

```text
POST INCIDENT
      │
      ▼
SimulationAdapter.get_mobility_state()
      │
      ▼
IntelligenceAdapter.generate_and_screen_plans()
      │
      ▼
CandidatePlan[]
PlanEstimate[]
      │
      ▼
SimulationAdapter.run_counterfactual_batch()
      │
      ▼
SimulationResult[]
      │
      ▼
IntelligenceAdapter.recommend()
      │
      ▼
Recommendation
      │
      ▼
WebSocket
      │
      ▼
Frontend
      │
      ▼
Human Approval
```

That is Role 3's entire mission.

---

# FINAL RESPONSE AFTER COMPLETION

Do not answer merely:

```text
done
```

Return:

## 1. Contract status

```text
MOSAIC-CONTRACT-v1.0
UNCHANGED / CHANGED
```

If changed, explain exactly why.

## 2. Backend status

```text
REST:
WebSocket:
State Store:
Workflow:
```

## 3. Integration status

```text
Role 1: READY / BLOCKED
Role 2: READY / BLOCKED
Role 4: READY / BLOCKED
```

## 4. Full-flow result

Show:

```text
Incident
→ MobilityState
→ CandidatePlans
→ PlanEstimates
→ SimulationResults
→ Recommendation
```

with one actual test run.

## 5. Railway demo

```text
PASS / FAIL
```

## 6. Accident demo

```text
PASS / FAIL
```

## 7. Human approval

```text
PASS / FAIL
```

## 8. Failure-recovery tests

Report results.

## 9. Performance

Actual measured timings.

## 10. Tests

Commands and results.

## 11. Files changed

Concise tree.

## 12. Git status

Show modified/untracked files.

## 13. Suggested commit

```text
feat: integrate MOSAIC backend orchestration and module workflow
```

Do not push unless explicitly requested.

Then STOP.