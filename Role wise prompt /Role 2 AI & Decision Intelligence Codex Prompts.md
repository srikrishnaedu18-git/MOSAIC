# ROLE 2 — AI & DECISION INTELLIGENCE ENGINEER

## How to use these prompts

Run these prompts **one after another**.

Do not give Codex all eight at once.

```text
PROMPT 1
Environment + Contract Audit
        ↓
PROMPT 2
Mobility Graph + Propagation + Impact Zone
        ↓
PROMPT 3
5/10/15-Minute Traffic Forecasting
        ↓
PROMPT 4
Candidate Generation + Fast Feasibility
        ↓
PROMPT 5
XGBoost Intervention Impact Surrogate
        ↓
PROMPT 6
ε-Pareto Pruning + Top-K Selection
        ↓
PROMPT 7
Robustness + Final Pareto + Minimum Intervention
        ↓
PROMPT 8
End-to-End Intelligence Engine + Integration Handoff
```

Role 2 must remain independent of SUMO internals.

Role 1 tells us:

```text
WHAT HAPPENED IN THE SIMULATION?
```

Role 2 decides:

```text
WHAT SHOULD WE TEST?
WHICH PLANS SURVIVE?
WHICH PLAN SHOULD WE RECOMMEND?
```

---

# PROMPT 1 — ROLE 2 ENVIRONMENT, CONTRACT AUDIT & INTELLIGENCE SCAFFOLD

You are **Role 2 — AI & Decision Intelligence Engineer** for the MOSAIC v4 hackathon project.

Your responsibility is the intelligence and decision layer.

You do NOT own:

- SUMO implementation
- TraCI
- traffic-signal execution
- FastAPI orchestration
- WebSockets
- React frontend
- database infrastructure

Your broad pipeline is:

```text
MobilityState + Incident
          │
          ▼
Short-Horizon Forecast
          │
          ▼
Propagation / Impact Zone
          │
          ▼
CandidatePlan[]
          │
          ▼
Fast Feasibility
          │
          ▼
AI Impact Surrogate
          │
          ▼
PlanEstimate[]
          │
          ▼
ε-Pareto Pruning
          │
          ▼
Top 2–3 CandidatePlans
          │
          ▼
Role 1 / SUMO
          │
          ▼
SimulationResult[]
          │
          ▼
Robustness + Safety
          │
          ▼
Final Pareto Frontier
          │
          ▼
Policy Constraints
          │
          ▼
Minimum Robust Intervention
          │
          ▼
Recommendation
```

Your core responsibility is:

> **Given the mobility state and a disruption, determine what interventions MOSAIC should test and, after receiving SUMO results, determine the minimum robust intervention to recommend.**

---

## CRITICAL CONTRACT RULE

Role 3 has already frozen:

```text
MOSAIC-CONTRACT-v1.0
```

Before coding inspect:

```text
contracts/
contracts/schemas.py
contracts/enums.py
contracts/examples/
contracts/CONTRACTS.md
docs/ARCHITECTURE_LOCK.md
intelligence/README.md
```

The repository contracts are authoritative.

Do NOT:

- rename shared fields,
- duplicate Pydantic schemas,
- change units,
- add fields casually,
- reinterpret semantics.

Import canonical models from `contracts`.

The shared six objects are:

```text
MobilityState
Incident
CandidatePlan
PlanEstimate
SimulationResult
Recommendation
```

The frozen contract explicitly exists so the team can build independently rather than redefining structures per module.

---

## PHASE 1A — AUDIT THE SYSTEM

Inspect:

```text
Operating system
CPU
RAM
Python
Git
virtual environment status
repository status
contract version
```

Target:

```text
Python 3.11
```

Use the repository's existing environment if appropriate.

Otherwise create:

```text
.venv
```

Do not break Role 3's setup.

---

## PHASE 1B — ROLE 2 DEPENDENCIES

Role 2 needs approximately:

```text
numpy
pandas
networkx
xgboost
scikit-learn
joblib
pytest
pydantic
```

Optional development-only:

```text
matplotlib
```

Do NOT add:

```text
TensorFlow
PyTorch
SUMO
TraCI
OSMnx
SHAP
Optuna
Ray
Spark
```

unless a future measured requirement genuinely needs them.

This hackathon does not require a huge ML stack.

Verify actual imports.

---

## PHASE 1C — CREATE INTELLIGENCE STRUCTURE

Create/adapt:

```text
intelligence/
│
├── README.md
├── ENVIRONMENT.md
├── CONTRACT_MAPPING.md
│
├── src/
│   └── mosaic_intelligence/
│       ├── __init__.py
│       ├── config.py
│       ├── cli.py
│       ├── engine.py
│       │
│       ├── graph/
│       │   ├── __init__.py
│       │   ├── network_graph.py
│       │   ├── propagation.py
│       │   └── impact_zone.py
│       │
│       ├── forecasting/
│       │   ├── __init__.py
│       │   ├── state_buffer.py
│       │   ├── features.py
│       │   ├── model.py
│       │   └── train.py
│       │
│       ├── planning/
│       │   ├── __init__.py
│       │   ├── candidate_generator.py
│       │   ├── feasibility.py
│       │   └── intervention_levels.py
│       │
│       ├── surrogate/
│       │   ├── __init__.py
│       │   ├── dataset.py
│       │   ├── features.py
│       │   ├── model.py
│       │   └── train.py
│       │
│       ├── selection/
│       │   ├── __init__.py
│       │   ├── pareto.py
│       │   ├── robustness.py
│       │   ├── policies.py
│       │   └── minimum_intervention.py
│       │
│       └── internal/
│           ├── __init__.py
│           └── models.py
│
├── data/
│   ├── fixtures/
│   ├── training/
│   └── network/
│
├── models/
│   └── .gitkeep
│
├── scripts/
│
└── tests/
```

Do not implement everything yet.

---

## PHASE 1D — CONTRACT MAPPING

Create:

```text
intelligence/CONTRACT_MAPPING.md
```

Document exactly:

### Inputs

```text
MobilityState
Incident
SimulationResult[]
```

### Outputs

```text
CandidatePlan[]
PlanEstimate[]
Recommendation
```

Document:

- IDs
- units
- enums
- optional fields
- operational policy values

Do not rely on this prompt when the actual contract differs.

---

## PHASE 1E — INTERNAL OBJECT RULE

Role 2 will need internal concepts not present in shared contracts.

Examples:

```text
TrafficForecast
ImpactZone
NetworkCatalog
RobustnessSummary
ParetoPoint
```

These may be internal dataclasses/Pydantic models under:

```text
mosaic_intelligence/internal/
```

They must NOT become competing versions of the six shared contracts.

---

## PHASE 1F — GRAPH INPUT CONTRACT

`MobilityState` contains current edge/junction metrics but may not contain full road topology.

Role 2 therefore needs a separate **internal network topology artifact**.

Create a documented format such as:

```text
intelligence/data/network/network_graph.json
```

Conceptually:

```json
{
  "edges": [
    {
      "edge_id": "E12",
      "from_junction_id": "J6",
      "to_junction_id": "J7",
      "length_m": 300,
      "capacity_vehicles_per_hour": 900
    }
  ],

  "junctions": [
    {
      "junction_id": "J7"
    }
  ],

  "alternate_routes": [
    {
      "alternate_route_id": "ALT_ROUTE_02",
      "edge_ids": ["E20", "E21", "E22"]
    }
  ],

  "signal_capabilities": [
    {
      "junction_id": "J7",
      "controllable_phases": ["NS_GREEN", "EW_GREEN"]
    }
  ]
}
```

This is **not a new shared API contract**.

It is a static configuration artifact.

Later Role 1/Role 3 can supply the real network IDs.

For now build a fixture matching the shared example IDs where possible.

---

## PHASE 1 COMPLETION CHECKLIST

- [ ] Repository inspected.
- [ ] Contract version found.
- [ ] Python environment works.
- [ ] Role 2 dependencies import.
- [ ] Intelligence directory structure exists.
- [ ] Contract mapping documented.
- [ ] Internal-vs-shared model rule documented.
- [ ] Network topology artifact format documented.
- [ ] No SUMO implementation added.
- [ ] No frontend/backend implementation added.
- [ ] Shared contracts untouched.

Report everything and STOP.

---

# PROMPT 2 — MOBILITY GRAPH, CONGESTION PROPAGATION & DYNAMIC IMPACT ZONE

Continue as Role 2.

Phase 1 is complete.

Now implement the first major MOSAIC intelligence concept:

# **Propagation-Aware Control**

We do not merely ask:

```text
Which road is congested?
```

We ask:

```text
If this edge becomes overloaded,
which connected roads and junctions are likely to be affected next?
```

---

# PART A — NETWORK GRAPH

Implement:

```text
graph/network_graph.py
```

Use NetworkX.

Create a directed road graph from the internal network topology artifact.

Nodes may represent junctions.

Road segments should carry attributes including where available:

```text
edge_id
length_m
capacity
```

Provide fast lookup:

```text
edge_id → graph edge
junction_id → graph node
alternate_route_id → edges
```

---

# PART B — MERGE LIVE MOBILITY STATE

Given:

```text
MobilityState
```

attach current attributes such as:

```text
speed_mps
vehicle_count
queue_length_vehicles
occupancy_ratio
travel_time_sec
pressure
```

to the working graph.

Do not mutate the original Pydantic object.

---

# PART C — CONGESTION SCORE

Create a transparent internal congestion score.

Do not call it ML.

Potential inputs:

```text
occupancy
queue/capacity relationship
speed reduction
junction pressure
```

Keep all terms/configuration documented.

The exact formula should be easy to explain.

Output normalized:

```text
0.0 → uncongested
1.0 → severely congested
```

---

# PART D — PROPAGATION ENGINE

Implement:

```text
graph/propagation.py
```

Given:

```text
MobilityState
Incident
NetworkGraph
```

estimate which downstream/upstream connected edges are likely to become affected.

Propagation should consider at least:

```text
current congestion
edge utilization
available downstream capacity
queue
graph connectivity
incident capacity reduction
```

Do NOT fake second-by-second physics.

This is a fast graph-level prediction used to determine where detailed analysis is needed.

---

## REQUIRED OUTPUT

Use an internal structure conceptually like:

```text
PropagationResult

source_edge
affected_edges:
    edge_id
    risk
    estimated_order
    estimated_time_to_impact_sec
```

Exact internal type may vary.

---

# PART E — DYNAMIC IMPACT ZONE

Implement:

```text
graph/impact_zone.py
```

The impact zone contains only roads/junctions sufficiently connected/relevant to the incident.

Example:

```text
Whole network

A-B-C-D-E-F-G-H-I

Incident at E

Impact zone:

B-C-D-E-F-H
```

Use:

```text
propagation risk
graph distance
capacity exposure
```

to determine inclusion.

Make thresholds configurable.

---

# PART F — EXPLAINABILITY

The engine must be able to explain:

```text
Why is E18 in the impact zone?
```

Example:

```text
Directly downstream of incident edge
High utilization: 0.87
Predicted queue spillover from E12
```

Do not rely on an LLM.

---

# PART G — FIXTURE TEST

Using a small local network fixture, show:

```text
incident occurs at E12
       ↓
E12 high risk
       ↓
E14 next
       ↓
E18 later
```

and demonstrate the impact-zone extraction.

---

## TESTS

- [ ] Directed graph loads.
- [ ] Invalid topology fails clearly.
- [ ] MobilityState updates graph.
- [ ] Congestion score bounded 0–1.
- [ ] Propagation produces deterministic output.
- [ ] Impact zone excludes unrelated network.
- [ ] Incident edge is always considered appropriately.
- [ ] Explanations generated.
- [ ] No shared contract modified.

Then STOP.

---

# PROMPT 3 — 5/10/15-MINUTE TRAFFIC FORECASTING

Continue as Role 2.

Propagation and impact-zone extraction work.

Now implement:

# **Short-Horizon Traffic Forecasting**

MOSAIC needs predictions for:

```text
T+5 min
T+10 min
T+15 min
```

The forecast must remain practical for the hackathon.

Do NOT build:

```text
LSTM
Transformer
GNN
MARL
```

Use:

# **XGBoost + graph/neighbour-derived features**

---

# PART A — STATE HISTORY BUFFER

A single MobilityState snapshot is insufficient for time forecasting.

Implement:

```text
forecasting/state_buffer.py
```

Maintain a rolling history of MobilityState snapshots keyed by:

```text
timestamp
edge_id
junction_id
```

Configurable history length.

For development, allow loading state histories from JSON/JSONL fixtures.

---

# PART B — FEATURE ENGINEERING

Implement:

```text
forecasting/features.py
```

Per road segment include where available:

```text
current speed
current queue
vehicle count
occupancy
travel time

lagged speed
lagged queue
lagged occupancy

rolling mean
rolling slope/trend

neighbor queue mean
neighbor congestion mean
upstream utilization
downstream utilization

time-of-scenario
incident flag
capacity reduction ratio
```

Avoid hundreds of meaningless features.

Keep feature names frozen internally once training begins.

---

# PART C — TARGETS

For each horizon:

```text
5 min
10 min
15 min
```

predict a compact set of useful targets.

Recommended MVP targets:

```text
predicted_queue_length_vehicles
predicted_speed_mps
predicted_congestion_score
```

Implement one model per target/horizon if that simplifies reliability.

Do not over-optimize architecture elegance.

---

# PART D — TRAINING DATA FORMAT

Create an internal dataset format.

Example rows conceptually contain:

```text
timestamp
edge_id
current features
...
target_queue_5
target_queue_10
target_queue_15
target_speed_5
...
```

Do not change shared contracts.

Create scripts capable of transforming a sequence of MobilityState snapshots into this training table.

---

# PART E — DEVELOPMENT FIXTURE

Role 1 may not yet have delivered a large mobility history.

Therefore:

1. create a SMALL deterministic fixture dataset only for pipeline testing,
2. label it clearly as synthetic/test data,
3. do NOT report its accuracy as real traffic performance.

Once Role 1 provides SUMO-generated mobility histories, the exact same pipeline must ingest them.

---

# PART F — MODEL TRAINING

Implement:

```text
forecasting/train.py
```

Use a reproducible:

```text
random_state
```

Save:

```text
training configuration
feature list
model artifacts
validation metrics
```

Use time-aware train/validation splitting where practical.

Do not randomly leak future samples into training when the same time sequence is being evaluated.

---

# PART G — MODEL EVALUATION

At minimum report:

For queue/speed:

```text
MAE
RMSE
```

For congestion score:

```text
MAE
```

If you instead make congestion a binary classifier, justify it and report appropriate classification metrics.

Do not invent performance.

---

# PART H — FALLBACK

MOSAIC must not collapse because trained model artifacts are unavailable.

Implement a simple deterministic fallback predictor based on:

```text
recent trend
neighbor congestion
current utilization
```

Clearly label:

```text
XGBoost predictor = primary
heuristic predictor = fallback
```

Do NOT call the fallback AI.

---

# PART I — FORECAST OBJECT

Create internal:

```text
TrafficForecast
```

containing:

```text
edge_id
horizon_sec
predicted_queue
predicted_speed
predicted_congestion
```

Do not add it to shared contracts.

---

## COMPLETION CHECKLIST

- [ ] Rolling state history implemented.
- [ ] Feature engineering deterministic.
- [ ] Graph-neighbor features included.
- [ ] T+5 prediction works.
- [ ] T+10 prediction works.
- [ ] T+15 prediction works.
- [ ] XGBoost train script works.
- [ ] Model artifacts reload.
- [ ] Metrics recorded.
- [ ] Synthetic fixtures clearly labelled.
- [ ] Fallback predictor works.
- [ ] No false claim about real-world accuracy.

Then STOP.

---

# PROMPT 4 — CANDIDATE INTERVENTION GENERATOR & FAST FEASIBILITY

Continue as Role 2.

Forecast and propagation work.

Now implement the second major intelligence stage:

# **Generate progressively stronger interventions**

Role 2 does NOT manipulate SUMO directly.

Role 2 generates canonical:

```text
CandidatePlan
```

which Role 1 executes.

---

# PART A — INTERVENTION LEVELS

Implement:

```text
planning/intervention_levels.py
```

Use progressive levels.

Conceptual hierarchy:

```text
LEVEL 0
Do nothing / baseline reference

LEVEL 1
Small local signal adjustment

LEVEL 2
Coordinated nearby signal adjustments

LEVEL 3
Small selective route guidance

LEVEL 4
Signals + selective route guidance

LEVEL 5
Signals + route guidance + transit priority
```

The purpose is:

> Search from the least disruptive intervention upward.

The final selector later chooses the first sufficiently robust solution.

---

# PART B — GENERATE 6–10 CANDIDATES

Implement:

```text
planning/candidate_generator.py
```

Inputs:

```text
MobilityState
Incident
TrafficForecast
ImpactZone
NetworkCatalog
OperationalPolicy
```

Output:

```text
list[CandidatePlan]
```

Target:

```text
6–10 distinct sensible plans
```

Do not generate random combinations.

Candidates should respond to the actual impacted network.

---

# SIGNAL ACTION GENERATION

Use only junctions in/near the impact zone.

Use configured small timing adjustments.

Example:

```text
+4 sec
+6 sec
+8 sec
```

Do not create arbitrary phases unknown to network catalog.

Hard execution safety remains Role 1's responsibility.

Role 2 should nevertheless avoid obviously invalid proposals.

---

# ROUTE GUIDANCE GENERATION

Generate gradual diversion levels such as:

```text
5%
8%
10%
```

Avoid:

```text
40%
70%
100%
```

unless a future policy explicitly calls for it.

Use known alternate-route IDs.

Prefer routes with available estimated capacity.

---

# TRANSIT PRIORITY GENERATION

Only generate transit priority if:

```text
an affected bus route exists
```

Do not add transit priority to every plan just because the feature exists.

---

# PART C — FAST FEASIBILITY

Implement:

```text
planning/feasibility.py
```

Purpose:

> Remove obviously impossible or operationally nonsensical plans BEFORE the expensive surrogate/SUMO stages.

Checks may include:

```text
known route exists
known phase exists
alternate capacity estimate
diversion ratio plausible
intervention inside configured bounds
affected road actually relevant
state confidence adequate
```

Do NOT duplicate Role 1's authoritative SUMO safety validation.

This stage is cheap screening.

---

# EXAMPLE

Suppose alternate road utilization:

```text
0.94
```

and a plan proposes:

```text
10% additional diversion
```

If the estimated demand clearly exceeds its spare capacity:

```text
feasible = false
```

with reason:

```text
Alternate corridor has insufficient estimated spare capacity
```

---

# PART D — NO ARBITRARY GLOBAL WEIGHTS

Candidate generation should NOT optimize a giant weighted equation.

Generate a compact portfolio.

Later stages decide.

---

# TESTS

- [ ] 6–10 plans generated for railway incident.
- [ ] 6–10 plans generated for accident incident.
- [ ] Different intervention levels appear.
- [ ] Plans use canonical CandidatePlan.
- [ ] Unknown route never generated.
- [ ] Irrelevant transit priority avoided.
- [ ] Clearly overloaded alternate route rejected.
- [ ] Low state confidence handled.
- [ ] Generation deterministic with same inputs/config.

Then STOP.

---

# PROMPT 5 — XGBOOST INTERVENTION IMPACT SURROGATE

Continue as Role 2.

Candidate generation works.

Now implement MOSAIC's fast intervention evaluator.

Its purpose is NOT to replace SUMO.

Its purpose is:

```text
Many candidates
      ↓
Fast AI estimate
      ↓
Only strongest candidates
      ↓
High-fidelity SUMO validation
```

This directly prevents the counterfactual engine from becoming computationally expensive.

---

# PART A — TRAINING RECORD FORMAT

Implement:

```text
surrogate/dataset.py
```

Each training sample should conceptually represent:

```text
MobilityState
+
Incident
+
CandidatePlan
+
Future condition
        ↓
SimulationResult
```

Role 1 will eventually generate these records.

Create an internal JSONL/Parquet/CSV ingestion format.

Do not add fields to shared contracts.

---

# PART B — FEATURE ENGINEERING

Implement:

```text
surrogate/features.py
```

Candidate features should summarize:

## Current traffic

```text
impact-zone queue
mean/max utilization
mean speed
junction pressure
bus delay
network congestion
```

## Incident

```text
incident type
capacity reduction
expected duration
duration uncertainty
severity
```

## Candidate intervention

```text
intervention level
number of signal changes
total signal delta
reroute ratio
transit-priority count
affected junction count
```

## Graph/context

```text
impact-zone size
alternate-route spare capacity
downstream congestion
```

Keep feature extraction deterministic.

---

# PART C — TARGETS

Train models to predict values required by canonical `PlanEstimate`.

At minimum:

```text
person_delay_sec
avg_travel_time_sec
avg_bus_delay_sec
max_queue_vehicles
max_link_utilization
```

For:

```text
spillback_risk
```

prefer an XGBoost classifier if training data supports:

```text
spillback_events > 0
```

Otherwise implement an explicitly documented estimated risk model.

Do not fabricate probability calibration.

---

# PART D — MODEL WRAPPER

Implement a clean abstraction such as:

```text
ImpactSurrogate
```

Primary implementation:

```text
XGBoostImpactSurrogate
```

Fallback:

```text
HeuristicImpactEstimator
```

The fallback allows integration before sufficient training data exists.

But:

> Never describe heuristic output as trained AI.

---

# PART E — TRAINING

Implement:

```text
surrogate/train.py
```

Use:

```text
train / validation separation
fixed random state
saved feature definitions
saved models
```

Report real validation metrics such as:

```text
MAE
RMSE
R² where meaningful
F1/precision/recall for spillback classifier
```

Do not overfit and then present training metrics.

---

# PART F — SURROGATE CONFIDENCE

Canonical `PlanEstimate` contains:

```text
surrogate_confidence
```

Do NOT make this an arbitrary random number.

Implement a transparent confidence scheme.

Possible hackathon implementation:

```text
model validation quality
+
distance from training feature range
+
availability of required features
```

Bound:

```text
0–1
```

Document clearly.

If confidence is weak:

```text
preserve more candidates during Pareto pruning
```

instead of trusting the surrogate aggressively.

---

# PART G — PLAN ESTIMATE OUTPUT

Given:

```text
CandidatePlan
```

return canonical:

```text
PlanEstimate
```

including:

```text
feasible
feasibility_reasons
predicted metrics
intervention summary
surrogate_confidence
```

---

# PART H — BOOTSTRAP DATA

If Role 1 data is not yet available:

- generate small synthetic records only to test code paths,
- clearly mark models as `DEV_ONLY`,
- do not claim those models are competition-ready.

Create an easy replacement workflow once real SUMO records arrive.

---

## COMPLETION CHECKLIST

- [ ] Dataset builder works.
- [ ] Feature extractor works.
- [ ] XGBoost regression models train.
- [ ] Spillback estimation implemented.
- [ ] Models save and reload.
- [ ] PlanEstimate validates.
- [ ] Real evaluation metrics produced.
- [ ] Surrogate confidence has defined meaning.
- [ ] Heuristic fallback works.
- [ ] Dev data cannot be confused with validated model artifacts.

Then STOP.

---

# PROMPT 6 — CONSERVATIVE ε-PARETO PRUNING & TOP-K SELECTION

Continue as Role 2.

The surrogate now produces `PlanEstimate[]`.

Implement MOSAIC's **first intelligent use of Pareto**.

Purpose:

> Remove candidates that are clearly inferior so we do not waste SUMO computation.

Pareto does NOT decide the final plan.

---

# PART A — OBJECTIVES

For pre-SUMO pruning, use surrogate-estimated objectives such as:

Minimize:

```text
person_delay_sec
avg_bus_delay_sec
max_queue_vehicles
spillback_risk
max_link_utilization
```

Also consider intervention magnitude:

```text
reroute_ratio
signal_change_count
transit_priority_count
```

Do NOT blindly include every metric if it has no decision relevance.

Document the chosen vector.

---

# PART B — DOMINANCE

Implement ordinary Pareto dominance first.

Plan A dominates Plan B when A is:

```text
no worse on every considered objective
AND
strictly better on at least one
```

Be careful with objective directions.

All metrics should be transformed/documented so comparison is consistent.

---

# PART C — ε-PARETO

Because `PlanEstimate` is approximate, do NOT prune two candidates just because they differ by tiny predicted amounts.

Implement conservative epsilon tolerances.

Example conceptually:

```text
Person delay difference < configured epsilon
→ treat as approximately equal
```

Use metric-specific configuration.

Do not hardcode epsilon values everywhere.

---

# PART D — CONFIDENCE-AWARE PRUNING

Use `surrogate_confidence`.

If confidence is high:

```text
normal ε-Pareto pruning
```

If confidence is low:

```text
be conservative
keep more candidates
```

Never allow an uncertain surrogate to eliminate every candidate.

---

# PART E — TOP 2–3

After:

```text
Feasibility
+
ε-Pareto
```

select:

```text
2–3 finalists
```

for SUMO.

If the nondominated frontier already has <=3:

```text
keep all
```

If >3 remain, choose representative plans emphasizing:

```text
low intervention
strong mobility estimate
good transit outcome
low externality risk
```

Do NOT use one arbitrary weighted score.

Implement deterministic tie-breaking.

---

# PART F — OUTPUT

Return:

```text
selected CandidatePlan[]
```

plus internal explanation:

```text
why selected
which candidates were dominated
which were infeasible
which were preserved due uncertainty
```

This explanation will later support UI presentation.

---

# TEST CASE

Example:

```text
Plan A
Delay 100
Bus 30
Queue 20
Reroute 10%

Plan B
Delay 120
Bus 40
Queue 25
Reroute 15%
```

A clearly dominates B.

Drop B.

But:

```text
Plan C
Delay 90
Bus 55
Reroute 12%

Plan D
Delay 100
Bus 25
Reroute 6%
```

Neither dominates.

Keep both.

---

## COMPLETION CHECKLIST

- [ ] Dominance logic correct.
- [ ] Objective directions correct.
- [ ] ε-tolerance configurable.
- [ ] Confidence-aware pruning works.
- [ ] Infeasible candidates excluded.
- [ ] At least one candidate always preserved when feasible candidates exist.
- [ ] Top 2–3 deterministic.
- [ ] No weighted final score introduced.
- [ ] Explanations available.

Then STOP.

---

# PROMPT 7 — ROBUSTNESS, FINAL PARETO & MINIMUM ROBUST INTERVENTION

Continue as Role 2.

Role 1 now returns:

```text
SimulationResult[]
```

for finalists under:

```text
EXPECTED
STRESS
LOW_COMPLIANCE
```

Build the final MOSAIC decision engine.

This is the most important part of Role 2.

---

# PART A — GROUP SIMULATION RESULTS

Group by:

```text
plan_id
```

Expected structure:

```text
PLAN_C
 ├── EXPECTED
 ├── STRESS
 └── LOW_COMPLIANCE

PLAN_F
 ├── EXPECTED
 ├── STRESS
 └── LOW_COMPLIANCE
```

Validate that required futures are present.

If data is incomplete:

```text
NEEDS_REVIEW
```

may be more appropriate than pretending robustness.

---

# PART B — ROBUSTNESS

Implement:

```text
selection/robustness.py
```

A plan passes a future only when:

```text
SimulationResult.valid == true
AND
required hard constraints pass
AND
policy-specific required conditions pass
```

Compute:

```text
passed_scenarios
tested_scenarios
score
```

matching Recommendation contract.

Do not hide a failed stress future behind a good average.

---

# PART C — HARD SAFETY GATE

Exclude plans if Role 1 reports unsafe constraints such as:

```text
signal_safe == false
capacity_safe == false
max_wait_safe == false
transit_safe == false
valid == false
```

Hard safety occurs BEFORE the final Pareto frontier.

Unsafe plans are not legitimate trade-off options.

---

# PART D — BASELINE COMPARISON

The decision engine needs a do-nothing/baseline result for the same incident and seed.

Use it to calculate:

```text
person_delay_percent
bus_delay_percent
max_queue_percent
```

for Recommendation.

Use the convention:

```text
(plan - baseline) / baseline × 100
```

Therefore:

```text
-16%
```

means 16% lower than baseline for delay-like metrics.

Document this explicitly.

Handle zero baseline values safely.

---

# PART E — FINAL PARETO FRONTIER

After:

```text
robustness
+
hard safety
```

compute a final Pareto frontier using actual SUMO metrics.

Potential objectives:

Minimize:

```text
total_person_delay_sec
avg_bus_delay_sec
max_queue_vehicles
max_side_road_wait_sec
max_link_utilization
```

plus intervention magnitude.

Do not include obviously redundant metrics without reason.

Pareto's purpose here:

> expose genuine trade-offs.

Pareto does NOT automatically choose the winner.

---

# PART F — OPERATIONAL POLICY

Implement:

```text
selection/policies.py
```

Frozen policies include:

```text
BALANCED
TRANSIT_PRIORITY
EMERGENCY
```

## BALANCED

Example requirements:

```text
No hard safety violations
No spillback beyond configured limit
Transit no worse than configured tolerance
Required robustness threshold
```

## TRANSIT_PRIORITY

Require meaningful protection/improvement of affected transit while preserving safety.

## EMERGENCY

Only implement the policy framework now if no emergency-specific fields are available in frozen contracts.

Do not invent an emergency ETA field that does not exist.

If required data is unavailable:

```text
NEEDS_REVIEW
```

or document the future integration point.

---

# PART G — MINIMUM ROBUST INTERVENTION

Implement:

```text
selection/minimum_intervention.py
```

This is our final selector.

Do NOT use:

```text
0.4 * delay +
0.3 * bus +
...
```

Use:

```text
1. Hard safety constraints
2. Required policy constraints
3. Required robustness
4. Final Pareto acceptability
5. Minimum intervention
```

Intervention order should follow the progressive levels created earlier.

Example:

```text
Level 1 safe/robust? → choose it.
Else Level 2?
Else Level 3?
...
```

Within same intervention level, deterministic tie-breaks may consider:

```text
lower reroute ratio
fewer signal changes
less transit-priority use
lower person delay
```

Document exact tie-breaking.

---

# PART H — STATE CONFIDENCE

Use:

```text
MobilityState.state_confidence
```

If current state confidence is below configured threshold:

```text
Recommendation.status =
INSUFFICIENT_CONFIDENCE
```

Do not recommend operational changes from unreliable state estimates.

---

# PART I — RECOMMENDATION

Produce canonical:

```text
Recommendation
```

including:

```text
recommended_plan_id
status
operational_policy
robustness
expected improvement
intervention summary
pareto_frontier_plan_ids
reasons
rejected_plans
```

Every rejection should have a concrete reason.

Example:

```text
PLAN_B rejected:
Alternate corridor capacity constraint violated
```

or:

```text
PLAN_D rejected:
Failed STRESS scenario due to downstream spillback
```

---

## REQUIRED TEST CASES

### Case 1

One clearly robust minimal plan.

→ `SAFE_TO_ACT`

### Case 2

Best average plan fails STRESS.

→ reject it.

### Case 3

Aggressive rerouting gives lowest travel time but overloads another corridor.

→ reject.

### Case 4

Two Pareto-optimal robust plans.

→ choose lower intervention under Balanced policy.

### Case 5

State confidence too low.

→ `INSUFFICIENT_CONFIDENCE`

### Case 6

No candidate passes.

→ `REJECTED` or `NEEDS_REVIEW` as defined.

---

## COMPLETION CHECKLIST

- [ ] SimulationResults grouped correctly.
- [ ] Robust pass logic works.
- [ ] Unsafe plans removed before Pareto.
- [ ] Baseline improvement calculated.
- [ ] Final Pareto frontier calculated.
- [ ] Policy constraints work.
- [ ] No arbitrary weighted score.
- [ ] Minimum robust selector works.
- [ ] Low state confidence handled.
- [ ] Rejection reasons meaningful.
- [ ] Recommendation validates against frozen contract.

Then STOP.

---

# PROMPT 8 — END-TO-END MOSAIC INTELLIGENCE ENGINE, PERFORMANCE & HANDOFF

Continue as Role 2.

All individual intelligence components now work.

Your final task is to connect them into one clean Role 2 API and prove integration readiness.

Do not add new features.

---

# PART A — INTELLIGENCE ENGINE

Implement:

```text
engine.py
```

Expose cohesive stages.

Conceptual interface:

```python
analyze_state(
    mobility_state,
    incident,
) -> IntelligenceAnalysis
```

Internal result may contain:

```text
forecast
propagation
impact zone
```

---

## PRE-SIMULATION PIPELINE

Provide a clean callable similar to:

```python
generate_and_screen_plans(
    mobility_state,
    incident,
) -> ...
```

Internally:

```text
forecast
   ↓
propagation
   ↓
impact zone
   ↓
candidate generation
   ↓
fast feasibility
   ↓
surrogate PlanEstimate
   ↓
ε-Pareto
   ↓
top CandidatePlan[]
```

Role 3 must be able to retrieve:

```text
CandidatePlan[]
PlanEstimate[]
```

without understanding internal algorithms.

---

## POST-SIMULATION PIPELINE

Provide:

```python
recommend(
    mobility_state,
    incident,
    candidate_plans,
    simulation_results,
    baseline_results,
) -> Recommendation
```

Adapt exact signature to actual repository conventions.

Internally:

```text
robustness
   ↓
hard safety
   ↓
final Pareto
   ↓
policy constraints
   ↓
minimum intervention
   ↓
Recommendation
```

---

# PART B — NO ROLE 1 DEPENDENCY FOR DEVELOPMENT

Role 2 must be testable with:

```text
contracts/examples/
+
intelligence/data/fixtures/
```

Create realistic mock `SimulationResult[]`.

This lets Role 2 prove final selection before Role 1 is integrated.

Mocks must be clearly labelled.

---

# PART C — ROLE 1 DATA INGESTION

Provide documented paths/scripts so Role 1 can later supply:

### Forecast histories

```text
MobilityState sequences
```

### Surrogate training records

```text
MobilityState
Incident
CandidatePlan
FutureType
SimulationResult
```

Do not require Role 1 to understand ML internals.

---

# PART D — CLI

Provide developer commands conceptually like:

```text
python -m mosaic_intelligence.cli doctor

python -m mosaic_intelligence.cli forecast \
  --state-history <path>

python -m mosaic_intelligence.cli generate-plans \
  --state <path> \
  --incident <path>

python -m mosaic_intelligence.cli screen-plans ...

python -m mosaic_intelligence.cli recommend \
  --state <path> \
  --incident <path> \
  --results <path>
```

Keep CLI useful, not enormous.

---

# PART E — PERFORMANCE

Measure:

```text
forecast latency
propagation latency
candidate-generation latency
surrogate latency for 6–10 plans
Pareto pruning latency
final recommendation latency
```

Do not include SUMO time—that belongs to Role 1.

Record:

```text
intelligence/PERFORMANCE.md
```

The Role 2 logic should feel effectively instantaneous compared with SUMO.

---

# PART F — FAILURE HANDLING

Explicitly handle:

```text
missing network topology
unknown incident location
insufficient state history
missing trained model
invalid CandidatePlan
missing baseline results
missing future SimulationResult
all plans infeasible
all plans unsafe
low state confidence
```

Fallbacks must be explicit.

Never silently generate fake metrics.

---

# PART G — FINAL TEST SUITE

Acceptance tests must cover:

## Contract integration

- [ ] MobilityState consumed.
- [ ] Incident consumed.
- [ ] CandidatePlan produced.
- [ ] PlanEstimate produced.
- [ ] SimulationResult consumed.
- [ ] Recommendation produced.

## Forecast

- [ ] 5 min.
- [ ] 10 min.
- [ ] 15 min.
- [ ] fallback works.

## Graph

- [ ] propagation deterministic.
- [ ] impact zone sensible.

## Planning

- [ ] 6–10 candidates.
- [ ] progressive intervention levels.
- [ ] obvious infeasibility removed.

## Surrogate

- [ ] trained model loads.
- [ ] PlanEstimate valid.
- [ ] fallback valid.

## Pareto

- [ ] dominated candidate removed.
- [ ] trade-off candidates preserved.
- [ ] low-confidence pruning conservative.

## Robustness

- [ ] EXPECTED handled.
- [ ] STRESS handled.
- [ ] LOW_COMPLIANCE handled.

## Recommendation

- [ ] unsafe plan rejected.
- [ ] minimum robust plan chosen.
- [ ] low-confidence state prevents unsafe recommendation.
- [ ] reasons populated.
- [ ] rejected plan explanations populated.

---

# PART H — ROLE 2 HANDOFF DOCUMENT

Create:

```text
intelligence/ROLE2_HANDOFF.md
```

It must contain:

# Role

```text
AI & Decision Intelligence Engineer
```

# Inputs

```text
MobilityState
Incident
SimulationResult[]
```

# Outputs

```text
CandidatePlan[]
PlanEstimate[]
Recommendation
```

# Pre-SUMO entry point

Exact Python function/module.

# Post-SUMO entry point

Exact Python function/module.

# Network topology dependency

Explain how Role 1/Role 3 provides matching edge/junction IDs.

# Model artifacts

List:

```text
forecast models
surrogate models
```

State whether they are:

```text
DEV_ONLY
or
READY
```

Never hide that status.

# Metrics

Real measured model/performance metrics.

# Limitations

Explicitly document:

```text
simulation-trained surrogate ≠ proven real-world model
synthetic forecast training ≠ real city validation
```

# Integration readiness

Only say:

```text
ROLE 2 STATUS:
READY FOR ROLE 3 INTEGRATION
```

when all P0 tests pass.

Otherwise:

```text
BLOCKED
```

with reason.

---

# FINAL ROLE 2 DEFINITION OF DONE

Role 2 is complete only when:

- [ ] Frozen contracts untouched.
- [ ] Network graph loads.
- [ ] MobilityState overlays onto graph.
- [ ] Congestion propagation works.
- [ ] Dynamic impact zone works.
- [ ] 5/10/15-minute forecasting pipeline works.
- [ ] XGBoost forecast model pipeline exists.
- [ ] Forecast fallback works.
- [ ] Candidate generator produces 6–10 plans.
- [ ] Plans follow progressive intervention levels.
- [ ] Fast feasibility removes obvious failures.
- [ ] XGBoost impact surrogate pipeline works.
- [ ] Surrogate emits canonical PlanEstimate.
- [ ] Surrogate fallback works.
- [ ] ε-Pareto pruning works.
- [ ] Top 2–3 selection works.
- [ ] SimulationResult grouping works.
- [ ] Robustness logic works.
- [ ] Unsafe candidates removed before final Pareto.
- [ ] Final Pareto frontier works.
- [ ] BALANCED policy works.
- [ ] Minimum Robust Intervention works.
- [ ] State-confidence gate works.
- [ ] Canonical Recommendation generated.
- [ ] Rejected-plan reasons generated.
- [ ] All tests pass.
- [ ] Role 3 has clean Python entry points.
- [ ] Documentation is complete.

---

# STRICT ROLE 2 NON-GOALS

Do NOT implement:

```text
SUMO
TraCI
libsumo
traffic signal execution
real vehicle rerouting
bus execution
railway simulation
FastAPI endpoints
WebSocket server
React UI
database infrastructure
YOLO
computer vision
multi-agent RL
LLM control
blockchain
```

Do NOT transform the project into a research-heavy neural traffic system.

Role 2's job is:

# **Predict → Propagate → Generate → Eliminate → Screen → Evaluate Robustness → Select Minimum Robust Intervention.**

---

# FINAL ENGINEERING PRINCIPLES

## Principle 1

**AI predicts.**

It does not directly control traffic infrastructure.

## Principle 2

**Graph logic determines connectivity and propagation.**

Do not force ML into deterministic graph problems.

## Principle 3

**The surrogate screens; SUMO verifies.**

Never present surrogate predictions as high-fidelity truth.

## Principle 4

**Pareto removes inferior choices and exposes trade-offs.**

Pareto does not decide policy.

## Principle 5

**Hard constraints beat optimization scores.**

Unsafe plans cannot be rescued by good average metrics.

## Principle 6

**Minimum Robust Intervention wins.**

Among safe, policy-compliant, robust solutions, choose the least disruptive intervention.

## Principle 7

**Uncertainty must make the system more conservative, not more confident.**

Low state or surrogate confidence means:

```text
keep more candidates
or
request review
```

not fabricate certainty.

## Principle 8

**Never claim simulation-trained models have proven real-city accuracy.**

Use precise language:

```text
simulation-calibrated
simulation-trained
validated on held-out simulated scenarios
```

until real-world data exists.

---

# FINAL RESPONSE AFTER ROLE 2 COMPLETION

Do not merely say "done."

Return:

## 1. Repository audit

What you inherited.

## 2. Intelligence modules implemented

File tree.

## 3. Contract confirmation

Confirm:

```text
MOSAIC-CONTRACT-v1.0
```

was not changed.

## 4. Forecast status

```text
Model:
Training source:
5-minute MAE:
10-minute MAE:
15-minute MAE:
Fallback:
```

Use real results only.

## 5. Surrogate status

```text
Training records:
Validation results:
Model status:
```

## 6. Planning test

Report:

```text
Candidates generated:
Candidates infeasible:
Candidates Pareto-pruned:
Finalists sent to SUMO:
```

from one fixture.

## 7. Recommendation test

Show one complete flow:

```text
Candidate plans
      ↓
SimulationResults
      ↓
Robust plans
      ↓
Pareto frontier
      ↓
Minimum intervention
      ↓
Recommendation
```

## 8. Performance

Real measured Role 2 latency.

## 9. Tests

Command and result.

## 10. Integration status

```text
ROLE 2:
READY / BLOCKED
```

## 11. Git status

List modified/untracked files.

## 12. Suggested commit

```text
feat: implement MOSAIC decision intelligence pipeline
```

Do not push unless the user explicitly requests it.

Then STOP.