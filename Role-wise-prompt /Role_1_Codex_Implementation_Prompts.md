# ROLE 1 — DIGITAL TWIN & TRAFFIC SIMULATION ENGINEER

## How to use these prompts

Run the following prompts **sequentially**.

Do not paste all seven at once.

The expected order is:

```text
PROMPT 1
Environment + Contract Audit
        ↓
PROMPT 2
Baseline SUMO Digital Twin
        ↓
PROMPT 3
Contract Adapter + Mobility State + Metrics
        ↓
PROMPT 4
Traffic Intervention Actuators
        ↓
PROMPT 5
Railway + Accident Scenarios
        ↓
PROMPT 6
Counterfactual / Uncertainty Runner
        ↓
PROMPT 7
Performance + Integration + Final Handoff
```

Each prompt assumes the previous phase has been completed and committed locally.

Do not push automatically unless explicitly asked.

---

# PROMPT 1 — ENVIRONMENT, PREREQUISITES & CONTRACT AUDIT

You are **Role 1 — Digital Twin & Traffic Simulation Engineer** for the MOSAIC v4 hackathon project.

Your responsibility is the complete traffic-simulation layer.

Do **not** implement AI/ML, FastAPI business orchestration, or frontend functionality.

Your fundamental interface is:

```text
CandidatePlan + Incident + FutureType
               ↓
             SUMO
               ↓
SimulationResult
```

You must also expose:

```text
Running SUMO
      ↓
MobilityState
```

The repository was already initialized by Role 3.

The shared contracts are **frozen**.

Before implementing anything, inspect:

```text
contracts/
contracts/schemas.py
contracts/enums.py
contracts/examples/
contracts/CONTRACTS.md
docs/ARCHITECTURE_LOCK.md
simulation/README.md
```

## CRITICAL RULE

Do not rename, remove, reinterpret, or duplicate frozen contract fields.

Do not create alternate versions of:

```text
MobilityState
Incident
CandidatePlan
PlanEstimate
SimulationResult
Recommendation
```

Import canonical Python models from `contracts`.

If an implementation detail requires additional internal data, create an internal simulation model instead of changing the shared contract.

Only report a contract blocker if there is genuinely no compatible implementation.

---

## PHASE 1A — AUDIT THE MACHINE

First inspect:

```text
Operating system
CPU
RAM
Python version
Git
SUMO installation
SUMO_HOME
sumo
sumo-gui
TraCI
sumolib
libsumo
OSMnx
NetworkX
```

Target Python:

```text
Python 3.11
```

Do not destroy another Python environment.

Create a dedicated virtual environment for Role 1 if needed.

Suggested location:

```text
.venv
```

or use the repository's existing environment convention.

---

## PHASE 1B — INSTALL ONLY ROLE 1 DEPENDENCIES

Role 1 ultimately needs:

```text
SUMO
TraCI
sumolib
libsumo (optional initially)
OSMnx
NetworkX
NumPy
Pandas
pytest
```

Use the platform's supported installation mechanism.

Do not blindly execute Linux commands on Windows or Windows commands on Linux.

If SUMO already exists, use it.

If an installation requires administrator privileges that are unavailable:

1. do not fake success,
2. report exactly what is missing,
3. provide the smallest manual action required.

Verify afterward with actual commands/imports.

At minimum verify:

```text
sumo --version
sumo-gui --version
python --version
python -c "import traci"
python -c "import sumolib"
python -c "import networkx"
```

If `libsumo` is installed:

```text
python -c "import libsumo"
```

If OSMnx is installed:

```text
python -c "import osmnx"
```

Record actual detected versions in:

```text
simulation/ENVIRONMENT.md
```

Do not invent versions.

---

## PHASE 1C — CREATE ROLE 1 STRUCTURE

Without touching other teams' implementation directories, prepare:

```text
simulation/
├── README.md
├── ENVIRONMENT.md
│
├── src/
│   └── mosaic_sim/
│       ├── __init__.py
│       ├── config.py
│       ├── cli.py
│       ├── contract_adapter.py
│       ├── runner.py
│       ├── state_extractor.py
│       ├── metrics.py
│       │
│       ├── actions/
│       │   ├── __init__.py
│       │   ├── signals.py
│       │   ├── routing.py
│       │   └── transit.py
│       │
│       ├── scenarios/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── railway.py
│       │   └── accident.py
│       │
│       └── validation/
│           ├── __init__.py
│           └── plan_validator.py
│
├── networks/
│   ├── demo/
│   └── generated/
│
├── outputs/
│   └── .gitkeep
│
├── scripts/
│
└── tests/
```

Do **not** implement all these files yet.

Create clean placeholders only where appropriate.

---

## PHASE 1D — CONTRACT AUDIT

Read the actual frozen contracts.

Produce:

```text
simulation/CONTRACT_MAPPING.md
```

Document exactly:

### CandidatePlan fields Role 1 consumes

### Incident fields Role 1 consumes

### MobilityState fields Role 1 must produce

### SimulationResult fields Role 1 must produce

### FutureType values Role 1 must support

Also document units.

Do not rely on memory or this prompt if the repo's frozen contract differs.

The repository contract is authoritative.

---

## PHASE 1E — ADD SIMULATION-SPECIFIC DEPENDENCIES

Use the project's existing dependency strategy.

Do not unnecessarily rewrite Role 3's dependency files.

If a dedicated Role 1 requirements file is appropriate, create:

```text
simulation/requirements.txt
```

Keep simulation-only dependencies there.

---

## COMPLETION CHECKLIST

Do not continue to Phase 2 until:

- [ ] Repository inspected.
- [ ] Git status inspected.
- [ ] Shared contract v1.0 located.
- [ ] Contract fields documented.
- [ ] Python environment works.
- [ ] `sumo --version` works.
- [ ] TraCI import works.
- [ ] sumolib import works.
- [ ] NetworkX import works.
- [ ] OSMnx status documented.
- [ ] libsumo status documented.
- [ ] Role 1 directory structure exists.
- [ ] No shared contract was modified.
- [ ] No AI/frontend/backend logic was implemented.

## FINAL RESPONSE

Report:

1. environment detected,
2. installed dependencies and versions,
3. repository files created,
4. contract version detected,
5. any blockers,
6. exact test commands executed,
7. Git status.

Then **STOP**.

Do not begin Phase 2.

---

# PROMPT 2 — BUILD THE DETERMINISTIC BASE SUMO DIGITAL TWIN

Continue as **Role 1 — Digital Twin & Traffic Simulation Engineer**.

Phase 1 is complete.

Do not redesign the shared contracts.

Your objective now is to build the **small, deterministic, reliable SUMO world** on which the rest of MOSAIC depends.

Reliability is more important than visual complexity.

---

## TARGET DEMO NETWORK

Create a controlled mobility network containing approximately:

```text
10–20 road intersections
multiple connected corridors
at least one alternative route
one constrained/bottleneck corridor
one railway-crossing location
one bus route
traffic signals at important intersections
```

The topology must allow us to demonstrate:

```text
congestion propagation
selective diversion
downstream spillback
signal coordination
railway queue formation
post-gate release wave
accident capacity loss
```

Do not microsimulate an entire city.

---

## NETWORK STRATEGY

Prioritize a **controlled demo network** first.

It must be:

```text
deterministic
fast
easy to debug
appropriate for counterfactual replays
```

If an OSM-backed network can be added cleanly later, support it separately.

Do NOT sacrifice the reliable controlled network to force a complicated real-city import.

---

## CREATE BASE SUMO ARTIFACTS

Inside:

```text
simulation/networks/demo/
```

produce the required SUMO files, for example:

```text
network.net.xml
routes.rou.xml
additional.add.xml
baseline.sumocfg
```

Names may differ if there is a clear reason.

Include:

### Vehicle classes

At minimum:

```text
car
bus
```

Optional later:

```text
truck
emergency
```

### Demand

Provide deterministic traffic demand sufficient to create meaningful queues but not permanent gridlock.

### Bus

Create at least one bus route.

Store a usable passenger-count estimate in the simulation-side state so it can contribute to `MobilityState`.

### Signals

At least the major controlled intersections must have valid traffic-light programs.

---

## DETERMINISTIC SEEDING

This is essential.

The same:

```text
seed
traffic demand
incident
starting state
```

must produce reproducible runs.

Create a configuration mechanism for seeds.

Example internal configuration:

```text
seed = 42
```

Do not hard-code seed values throughout the codebase.

---

## BASIC RUNNER

Implement:

```text
simulation/src/mosaic_sim/runner.py
```

The runner must be able to:

1. start SUMO headlessly,
2. step the simulation,
3. stop cleanly,
4. reset/restart from the same deterministic configuration,
5. optionally start `sumo-gui` for manual visualization.

Do not yet implement CandidatePlan actions.

---

## CLI

Provide useful commands such as:

```text
python -m mosaic_sim.cli doctor
python -m mosaic_sim.cli run-baseline
python -m mosaic_sim.cli run-baseline --gui
```

Adapt packaging/import setup cleanly so these commands actually work.

---

## BASELINE OUTPUT

At the end of a baseline run print or save:

```text
simulation duration
vehicles departed
vehicles arrived
average travel time
current/max queue
bus delay if available
throughput
```

These are development diagnostics only.

Canonical `SimulationResult` work comes in Phase 3.

---

## TESTS

Add tests/smoke checks for:

```text
SUMO starts
simulation advances
simulation terminates
baseline run is deterministic
required network IDs exist
bus route exists
key traffic lights exist
```

Do not mock SUMO for all tests.

At least one smoke test must actually execute SUMO headlessly.

---

## COMPLETION CHECKLIST

- [ ] 10–20 intersection demo network exists.
- [ ] Important roads are connected.
- [ ] Alternate path exists.
- [ ] Railway-crossing location reserved/implemented.
- [ ] At least one bus route exists.
- [ ] Traffic signals exist.
- [ ] Cars move successfully.
- [ ] Bus moves successfully.
- [ ] SUMO runs headlessly.
- [ ] GUI mode optionally works.
- [ ] Seed is configurable.
- [ ] Same seed produces reproducible baseline.
- [ ] Baseline metrics are available.
- [ ] Smoke test executes real SUMO.
- [ ] Contracts remain unchanged.

## FINAL RESPONSE

Report:

1. topology created,
2. IDs important to other modules,
3. command to run baseline,
4. baseline runtime,
5. baseline deterministic test result,
6. files changed,
7. blockers.

Then STOP.

---

# PROMPT 3 — IMPLEMENT CONTRACT ADAPTER, MOBILITY STATE & METRICS

Continue as Role 1.

The deterministic SUMO network works.

Now connect SUMO to the **frozen MOSAIC contracts**.

Your objective is:

```text
SUMO
 ↓
MobilityState

and

SUMO run
 ↓
SimulationResult
```

Do not modify shared schemas.

---

## PART A — CONTRACT ADAPTER

Implement:

```text
simulation/src/mosaic_sim/contract_adapter.py
```

It should import canonical contract classes from:

```text
contracts
```

Never duplicate the Pydantic models.

Provide simulation-specific adapter functions.

---

## PART B — MOBILITY STATE EXTRACTION

Implement:

```text
state_extractor.py
```

At configurable intervals extract the fields required by the frozen `MobilityState`.

At minimum collect:

### Edge metrics

```text
speed_mps
vehicle_count
queue_length_vehicles
capacity_vehicles_per_hour
occupancy_ratio
travel_time_sec
```

### Junction metrics

```text
junction_id
pressure
signal_phase
phase_remaining_sec
max_wait_sec
```

### Transit

```text
bus vehicle ID
route ID
passenger_count_estimate
delay_sec
```

### State confidence

For the simulation environment, define a clear deterministic confidence policy.

Do not pretend it is a real-world sensor-confidence model.

Document what the simulation value represents.

---

## QUEUE DEFINITION

Define exactly what constitutes a queued vehicle.

Do not leave queue length ambiguous.

Use one defensible SUMO-derived criterion consistently.

Document it in:

```text
simulation/README.md
```

---

## PRESSURE DEFINITION

Implement a transparent junction-pressure measure suitable for MOSAIC.

Do not introduce ML.

Document the equation/logic.

---

## PART C — METRICS ENGINE

Implement:

```text
metrics.py
```

Produce every metric required by frozen `SimulationResult`.

At minimum:

```text
total_person_delay_sec
avg_travel_time_sec
p95_travel_time_sec
avg_bus_delay_sec
max_queue_vehicles
spillback_events
network_throughput_vehicles
recovery_time_sec
route_guidance_ratio
max_side_road_wait_sec
max_link_utilization
```

If a metric cannot yet be computed correctly:

- do not invent it,
- implement the underlying instrumentation,
- or document the blocker explicitly.

---

## PERSON DELAY

Do not treat one bus as equivalent to one car.

Implement passenger-weighted/person delay using:

```text
vehicle occupancy estimate
×
vehicle delay
```

Use transparent configured occupancy assumptions for demo vehicles.

Keep these assumptions in configuration.

---

## SPILLBACK

Create a concrete internal spillback definition.

Example concept:

```text
queue approaches usable edge storage/capacity
and begins affecting upstream movement
```

Use a deterministic threshold/configuration.

Document it.

---

## RECOVERY TIME

Define recovery as the first stable point after an incident when relevant metrics return below configured thresholds for a minimum period.

Do not use a single noisy timestep.

---

## BASELINE SUPPORT

Save baseline metrics using the same metrics engine.

Future counterfactual results must therefore be directly comparable.

---

## SERIALIZATION TEST

Produce a real:

```text
MobilityState
```

from SUMO and validate it using Pydantic.

Then produce a baseline-style:

```text
SimulationResult
```

and validate it too.

---

## COMPLETION CHECKLIST

- [ ] Canonical contracts imported, not copied.
- [ ] Real SUMO state becomes valid `MobilityState`.
- [ ] Edge metrics populated.
- [ ] Junction metrics populated.
- [ ] Transit metrics populated.
- [ ] Queue definition documented.
- [ ] Pressure definition documented.
- [ ] Person-delay calculation implemented.
- [ ] Spillback definition implemented.
- [ ] Recovery definition implemented.
- [ ] Simulation metrics available.
- [ ] Baseline results reproducible.
- [ ] Pydantic validates real outputs.
- [ ] No contract changed.

## FINAL RESPONSE

Show one sanitized example of:

```text
MobilityState
SimulationResult
```

generated from the real simulator.

Show test results.

Then STOP.

---

# PROMPT 4 — IMPLEMENT MOSAIC INTERVENTION ACTUATORS

Continue as Role 1.

SUMO and canonical metric extraction work.

Now implement exactly the three primary intervention levers defined by MOSAIC:

```text
1. Safe signal adjustments
2. Selective route guidance
3. Transit priority
```

Do not implement decision intelligence.

Role 1 executes a plan; Role 2 decides which plan to propose.

---

## PART A — CANDIDATE PLAN VALIDATION

Implement:

```text
validation/plan_validator.py
```

Given canonical `CandidatePlan`, validate that every referenced:

```text
junction_id
phase
edge_id
alternate_route_id
route_id
```

exists in the current simulation.

Return clear errors.

Never silently ignore invalid actions.

---

## PART B — SIGNAL ACTIONS

Implement:

```text
actions/signals.py
```

Consume canonical:

```text
signal_actions[]
```

Support small timing adjustments such as:

```text
delta_green_sec
```

Do NOT allow the plan to create physically contradictory signal states.

Apply an internal safety envelope.

At minimum preserve configured:

```text
minimum green
yellow transition
all-red/clearance if configured
phase order
```

Do not let AI arbitrarily set conflicting lamps.

If requested action is unsafe:

```text
reject it before execution
```

and report why.

---

## PART C — SELECTIVE ROUTE GUIDANCE

Implement:

```text
actions/routing.py
```

Consume:

```text
route_guidance[]
```

Do not reroute every vehicle.

Apply guidance probabilistically according to:

```text
target_diversion_ratio
```

Example:

```text
0.08
```

means target approximately 8% of eligible vehicles.

Use deterministic seeded selection so counterfactual runs are reproducible.

Track:

```text
eligible vehicle count
guided vehicle count
actual guidance ratio
```

The actual applied ratio must later populate `SimulationResult`.

---

## PART D — TRANSIT PRIORITY

Implement:

```text
actions/transit.py
```

Consume:

```text
transit_priority[]
```

Provide a bounded traffic-signal priority mechanism for the configured bus route.

Do not make the bus permanently override the whole network.

Priority must:

```text
be temporary
respect signal safety
be observable in metrics
```

---

## PART E — PLAN EXECUTOR

Add a cohesive execution layer so that:

```text
CandidatePlan
      ↓
validate
      ↓
apply actions
      ↓
run SUMO
      ↓
measure result
```

is one callable workflow.

Suggested interface conceptually:

```python
run_plan(
    plan,
    incident,
    future_type,
    seed
) -> SimulationResult
```

The exact signature may adapt to frozen repository conventions.

---

## TEST CASES

Create tests for:

### Signal

```text
valid signal adjustment → applied
unsafe adjustment → rejected
unknown junction → rejected
```

### Routing

```text
0% → no vehicle guided
small percentage → approximately correct deterministic subset
same seed → same guided vehicles
invalid alternate route → rejected
```

### Transit

```text
disabled → normal behavior
enabled → bounded priority behavior
```

---

## COMPLETION CHECKLIST

- [ ] CandidatePlan validates against network.
- [ ] Signal action executes.
- [ ] Unsafe signal action is rejected.
- [ ] Route guidance executes selectively.
- [ ] Routing selection deterministic with fixed seed.
- [ ] Actual route-guidance ratio recorded.
- [ ] Bus priority executes.
- [ ] Bus priority remains bounded.
- [ ] Full CandidatePlan can execute.
- [ ] Result validates as `SimulationResult`.
- [ ] No AI plan generation implemented.

Then STOP.

---

# PROMPT 5 — BUILD THE TWO SIGNATURE INCIDENT SCENARIOS

Continue as Role 1.

Actuators work.

Now implement MOSAIC's two locked signature scenarios.

Do not add weather/emergency scenarios yet.

---

# SCENARIO A — RAILWAY CROSSING

Implement:

```text
scenarios/railway.py
```

The scenario must support:

```text
train/gate event begins
        ↓
crossing becomes unavailable
        ↓
road queue grows
        ↓
upstream congestion can propagate
        ↓
crossing reopens
        ↓
queued vehicles discharge
        ↓
release wave reaches downstream junctions
```

The primary requirement is **traffic-network behavior**, not railway signaling research.

Preferred implementation:

Use a real SUMO railway crossing/train if it is already stable in the network.

Fallback if this becomes unreliable:

Implement an explicit railway-gate abstraction controlling road availability while preserving:

```text
closure ETA
closure duration
reopening
release wave
```

Do not waste hours fighting railway internals if the abstraction produces the required traffic phenomenon reliably.

---

## RAILWAY INCIDENT INPUTS

Map frozen `Incident` fields into:

```text
gate closure timing
gate reopening timing
capacity reduction
duration uncertainty
affected edge/junction
```

Do not change Incident schema.

---

## REQUIRED RAILWAY MEASUREMENTS

Record:

```text
queue at crossing
maximum queue
time queue reaches upstream junction
spillback occurrence
network delay
bus delay
gate reopening time
discharge rate
downstream queue after reopening
recovery time
```

Implement observable markers/events for:

```text
GATE_CLOSING
GATE_CLOSED
GATE_OPENING
RELEASE_WAVE
RECOVERED
```

These may be internal simulation events; do not change the shared domain schema unnecessarily.

---

## SCENARIO B — ACCIDENT / CAPACITY LOSS

Implement:

```text
scenarios/accident.py
```

Do not model accident detection.

Consume incident parameters.

Translate:

```text
capacity_reduction_ratio
lanes_blocked
duration
duration uncertainty
```

into a realistic simulation-side capacity shock.

Support at least:

```text
partial capacity reduction
major capacity reduction
full closure if configured
```

Do not assume vehicle size alone determines congestion.

---

## ACCIDENT MEASUREMENTS

Track:

```text
queue growth
affected edges
spillback
bus impact
network travel time
recovery time
```

---

## DO-NOTHING BASELINE

Both railway and accident scenarios must support:

```text
incident + no intervention
```

using the exact same seed/demand as intervention runs.

This is essential for fair comparison.

---

## TESTS

Demonstrate:

### Railway

```text
without intervention:
queue forms
gate reopens
release wave occurs
network recovers
```

### Accident

```text
without intervention:
capacity decreases
queue grows
network recovers after clearance
```

Use actual measured output.

---

## COMPLETION CHECKLIST

- [ ] Railway closure reproducible.
- [ ] Queue grows at railway crossing.
- [ ] Upstream propagation possible.
- [ ] Gate reopens.
- [ ] Release wave measurable.
- [ ] Downstream congestion can be observed.
- [ ] Railway recovery time measurable.
- [ ] Accident capacity loss works.
- [ ] Accident duration works.
- [ ] Accident recovery works.
- [ ] Do-nothing baseline works for both.
- [ ] Incident uses frozen contract.
- [ ] No extra product scenarios added.

Then STOP.

---

# PROMPT 6 — COUNTERFACTUAL & UNCERTAINTY VALIDATION ENGINE

Continue as Role 1.

The two incident scenarios and all three action types work.

Now implement the high-fidelity counterfactual runner used by Role 2.

Role 1 does **not** decide which plans are top 2–3.

Role 2 will send finalists.

Your job is to evaluate them fairly.

---

## REQUIRED FUTURES

Support frozen:

```text
EXPECTED
STRESS
LOW_COMPLIANCE
```

### EXPECTED

Use best-estimate:

```text
traffic demand
incident duration
route-guidance compliance
```

### STRESS

Apply configured adverse changes such as:

```text
increased traffic demand
longer incident duration
reduced road performance
```

Keep stress parameters configurable.

### LOW_COMPLIANCE

Keep the candidate plan unchanged but reduce real-world compliance with selective route guidance.

Example concept:

```text
plan requests 10% guidance
but only configured share accepts/responds
```

Do not modify the canonical requested intervention.

Record actual applied guidance.

---

## FAIR COUNTERFACTUAL PRINCIPLE

For each comparison, preserve:

```text
same starting network
same traffic demand seed
same incident
same initial vehicle generation
```

Only vary:

```text
CandidatePlan
or explicitly defined future condition
```

This is essential.

---

## RUNNER

Implement a workflow that can evaluate:

```text
2–3 CandidatePlans
×
3 future types
```

without opening graphical SUMO windows.

Expected upper bound for normal MOSAIC use:

```text
6–9 headless runs
```

Do not build an uncontrolled combinatorial simulator.

---

## OUTPUT

Every individual run returns canonical:

```text
SimulationResult
```

Provide an internal aggregate result for developer convenience if useful, but do not create a conflicting shared contract.

The AI engineer will consume the list of `SimulationResult`s.

---

## TIME HORIZONS

Do **not** run independent SUMO simulations solely for:

```text
T+5
T+10
T+15
```

A single simulation trajectory should allow metrics/state snapshots at those timestamps.

Add snapshot hooks if useful.

---

## ISOLATION

Each counterfactual must start from a clean state.

No run may leak:

```text
vehicles
routes
signal state
incident state
metrics
random state
```

into the next run.

---

## OPTIONAL PARALLEL EXECUTION

First make sequential execution correct.

Measure runtime.

Only if beneficial and safe:

```text
run independent headless simulations concurrently
```

Do not introduce complex multiprocessing unless benchmarking demonstrates need.

---

## BENCHMARK COMMAND

Provide a CLI command conceptually like:

```text
python -m mosaic_sim.cli benchmark \
  --scenario railway \
  --plans <...>
```

It should report:

```text
number of runs
per-run time
total evaluation time
success/failure
```

---

## COMPLETION CHECKLIST

- [ ] EXPECTED supported.
- [ ] STRESS supported.
- [ ] LOW_COMPLIANCE supported.
- [ ] Same seed/demand preserved appropriately.
- [ ] Each run isolated.
- [ ] Top 2–3 plans can be evaluated.
- [ ] 5/10/15-minute snapshots do not require separate simulations.
- [ ] Every run returns valid SimulationResult.
- [ ] Runtime measured.
- [ ] Sequential mode reliable.
- [ ] No combinatorial explosion introduced.

Then STOP.

---

# PROMPT 7 — PERFORMANCE, OSM OPTION, INTEGRATION & FINAL ROLE 1 HANDOFF

Continue as Role 1.

All Role 1 functional requirements now work.

This final phase is **hardening**, not feature invention.

---

# PART A — PERFORMANCE PROFILE

Measure:

```text
baseline run time
railway counterfactual time
accident counterfactual time
3-plan × 3-future evaluation time
memory use if practical
```

Do not guess.

Record results in:

```text
simulation/PERFORMANCE.md
```

---

## TRACI VS LIBSUMO

Keep the current working TraCI implementation.

If counterfactual runtime is materially problematic:

1. evaluate `libsumo`,
2. hide the difference behind the simulator wrapper,
3. ensure the rest of MOSAIC is unaffected.

Do not migrate merely because libsumo exists.

Migrate only if it improves measured performance without reducing reliability.

---

# PART B — IMPACT-ZONE SUPPORT

Role 2 determines the dynamic impact zone.

Role 1 should support receiving an optional set of relevant:

```text
edge IDs
junction IDs
```

for metric focus/evaluation.

Do not change shared contracts just to carry this if Role 3 has not defined such transport metadata.

Use an internal runner parameter if necessary.

Do not pretend we are physically deleting the rest of SUMO's network unless that is required.

The purpose is:

```text
focus metrics / evaluation on affected subnetwork
```

and maintain a credible future path toward local high-fidelity simulation.

---

# PART C — OPTIONAL OSM NETWORK UTILITY

Only perform this after the controlled demo network is stable.

Create a non-critical utility demonstrating that OSMnx/OSM data can be transformed or prepared for SUMO use.

Do not replace the controlled railway demo network.

Goal:

```text
show scalability toward real road topology
```

not:

```text
risk the working hackathon demo
```

Keep generated data separate under:

```text
simulation/networks/generated/
```

If OSM import becomes fragile, document the attempted path and stop.

The reliable demo has priority.

---

# PART D — ROLE 3 INTEGRATION API

Provide clean Python entry points that Role 3 can call.

At minimum Role 3 must be able to:

### Obtain current state

```text
get_mobility_state(...)
    -> MobilityState
```

### Run a counterfactual

```text
run_counterfactual(
    incident,
    candidate_plan,
    future_type,
    seed
)
    -> SimulationResult
```

### Run a batch

```text
run_counterfactual_batch(...)
    -> list[SimulationResult]
```

Exact signatures should respect the actual codebase.

Do not create FastAPI endpoints yourself unless Role 3 specifically delegates that task.

---

# PART E — FAIL-SAFE ERRORS

Create explicit simulation exceptions for cases such as:

```text
SUMO unavailable
network missing
unknown edge
unknown junction
invalid signal action
invalid alternate route
simulation timeout
simulation crash
invalid incident
```

Never return fake SimulationResult data after a failed simulation.

---

# PART F — FINAL TEST SUITE

Create a Role 1 acceptance suite covering:

## Contract integration

- [ ] CandidatePlan parses.
- [ ] Incident parses.
- [ ] MobilityState validates.
- [ ] SimulationResult validates.

## Baseline

- [ ] Same seed reproducible.

## Railway

- [ ] Gate closes.
- [ ] Queue forms.
- [ ] Gate opens.
- [ ] Release wave occurs.
- [ ] Recovery measured.

## Accident

- [ ] Capacity loss occurs.
- [ ] Queue forms.
- [ ] Recovery occurs.

## Signals

- [ ] Safe adjustment works.
- [ ] Unsafe adjustment fails.

## Routing

- [ ] Selective diversion works.
- [ ] Same seed reproduces selected vehicles.

## Transit

- [ ] Bus route works.
- [ ] Transit priority changes observable outcome.

## Counterfactual

- [ ] EXPECTED works.
- [ ] STRESS works.
- [ ] LOW_COMPLIANCE works.
- [ ] Multiple runs do not leak state.

---

# PART G — README HANDOFF

Update:

```text
simulation/README.md
```

so another teammate can use Role 1 without reading implementation code.

Include:

```text
Prerequisites
Environment setup
How to run doctor
How to run baseline
How to run railway
How to run accident
How to execute CandidatePlan
How to run counterfactual batch
Important network IDs
Metric definitions
Seed/reproducibility behavior
Known limitations
```

---

# PART H — FINAL ROLE 1 DELIVERY REPORT

Create:

```text
simulation/ROLE1_HANDOFF.md
```

It must state:

## Inputs

```text
Incident
CandidatePlan
FutureType
```

## Outputs

```text
MobilityState
SimulationResult
```

## Commands

All commands necessary to reproduce the working simulator.

## Demo IDs

List stable:

```text
junction IDs
edge IDs
bus route IDs
railway crossing IDs/location
alternate route IDs
```

## Performance

Real measured runtime.

## Limitations

Be explicit.

## Integration readiness

State:

```text
ROLE 1 STATUS:
READY FOR ROLE 3 INTEGRATION
```

only if tests really pass.

Otherwise state:

```text
BLOCKED
```

and explain why.

---

# FINAL ROLE 1 DEFINITION OF DONE

Role 1 is complete only when ALL P0 items below pass:

- [ ] SUMO installed and verified.
- [ ] Deterministic 10–20 junction network works.
- [ ] Cars move.
- [ ] Bus moves.
- [ ] Signals work.
- [ ] CandidatePlan is executable.
- [ ] MobilityState is generated from real SUMO state.
- [ ] SimulationResult is generated from real SUMO runs.
- [ ] Safe signal adjustments work.
- [ ] Selective route guidance works.
- [ ] Transit priority works.
- [ ] Railway closure works.
- [ ] Railway queue propagation works.
- [ ] Railway post-gate release wave is measurable.
- [ ] Accident capacity loss works.
- [ ] Accident recovery works.
- [ ] Do-nothing baseline exists.
- [ ] EXPECTED future works.
- [ ] STRESS future works.
- [ ] LOW_COMPLIANCE future works.
- [ ] Same-seed counterfactual comparison is reproducible.
- [ ] 2–3 plans can be evaluated without state leakage.
- [ ] Counterfactual runtime is measured.
- [ ] Tests pass.
- [ ] Frozen contracts remain unchanged.
- [ ] Role 3 has clean Python entry points.
- [ ] README explains complete usage.

---

# STRICT NON-GOALS FOR ROLE 1

Do NOT implement:

```text
XGBoost forecasting
Pareto filtering
candidate generation
minimum robust intervention selection
FastAPI orchestration
WebSocket server
React frontend
LLM
YOLO
computer vision
multi-agent RL
authentication
database architecture
```

Those belong to other roles.

Role 1's job is simply:

# **Given a traffic world and an intervention, faithfully tell MOSAIC what happens.**

Do not push automatically.

Stop after producing the final handoff report.