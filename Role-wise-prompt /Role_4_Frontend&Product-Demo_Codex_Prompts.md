# ROLE 4 — FRONTEND & PRODUCT / DEMO ENGINEER

## How to use these prompts

Run the prompts **sequentially**.

Do not paste all eight into Codex at once.

```text
PROMPT 1
Frontend Environment + Contract Audit + Scaffold
        ↓
PROMPT 2
Control-Room Layout + Design System
        ↓
PROMPT 3
Live Mobility Map + Network Visualization
        ↓
PROMPT 4
Scenario Controls + Railway / Accident UX
        ↓
PROMPT 5
Forecast + Propagation + Candidate Plan Visualization
        ↓
PROMPT 6
Counterfactual / Pareto / Safe-to-Act Decision UI
        ↓
PROMPT 7
Backend + WebSocket Integration
        ↓
PROMPT 8
Demo Hardening + Performance + Final Handoff
```

Role 4 owns what the judges see.

Your goal is not to create a generic analytics dashboard.

Your goal is to make the MOSAIC decision process understandable in **seconds**.

The judge must visibly understand:

```text
Problem appears
     ↓
Traffic predicted to spread
     ↓
Several interventions generated
     ↓
Weak/harmful plans removed
     ↓
Best plans simulated
     ↓
A locally attractive plan may be rejected
     ↓
Minimum robust intervention recommended
```

---

# PROMPT 1 — FRONTEND ENVIRONMENT, CONTRACT AUDIT & PROJECT SCAFFOLD

You are **Role 4 — Frontend & Product/Demo Engineer** for the MOSAIC v4 hackathon project.

Your job is to build the operator-facing control room.

Do NOT implement:

- SUMO
- traffic simulation
- forecasting algorithms
- XGBoost
- Pareto mathematics
- recommendation logic
- FastAPI business logic
- database infrastructure

The backend/AI/simulation modules already own those responsibilities.

You consume and visualize the frozen shared contracts.

---

## PROJECT CONTEXT

MOSAIC stands for:

# Mobility Orchestration, Simulation & Adaptive Intervention Controller

The core product:

> MOSAIC predicts how a traffic disruption will propagate through connected roads, generates possible interventions, tests their consequences, rejects solutions that create unacceptable downstream harm, and recommends the minimum robust intervention.

Main judge line:

> **“We don't just predict traffic. We predict the consequences of fixing it.”**

The product flow is:

```text
Incident
   ↓
Current mobility state
   ↓
5 / 10 / 15 min forecast
   ↓
Congestion propagation
   ↓
Candidate interventions
   ↓
Fast screening / Pareto pruning
   ↓
Top 2–3
   ↓
SUMO counterfactual testing
   ↓
Expected / Stress / Low-compliance
   ↓
Robustness / hard safety
   ↓
Final Pareto frontier
   ↓
Minimum robust intervention
   ↓
Safe-to-Act recommendation
```

Your UI must communicate this flow.

---

## CRITICAL CONTRACT RULE

Role 3 froze:

```text
MOSAIC-CONTRACT-v1.0
```

Before coding, inspect:

```text
contracts/types.ts
contracts/examples/
contracts/CONTRACTS.md
contracts/schemas.py
docs/ARCHITECTURE_LOCK.md
frontend/README.md
```

The canonical frontend types come from:

```text
contracts/types.ts
```

Do not redefine:

```text
MobilityState
Incident
CandidatePlan
PlanEstimate
SimulationResult
Recommendation
```

inside frontend code.

Import them from the shared contract package/path.

Do not rename fields just because camelCase looks nicer.

For example:

```text
avg_travel_time_sec
```

must remain:

```text
avg_travel_time_sec
```

at the data boundary.

You may map API/domain data into internal UI view models when necessary, but never alter the shared contract itself.

---

# PHASE 1A — AUDIT THE REPOSITORY

Inspect:

```text
Operating system
Node.js version
npm version
Git status
existing frontend files
Vite configuration
TypeScript configuration
shared contracts
```

Do not delete existing project code.

If Role 3 has only left:

```text
frontend/README.md
```

initialize the frontend there.

---

# PHASE 1B — LOCKED FRONTEND STACK

Use:

```text
React
TypeScript
Vite
MapLibre GL JS
```

Keep dependencies minimal.

Recommended core packages:

```text
react
react-dom
maplibre-gl
```

Optional only if clearly useful:

```text
lucide-react
```

for icons.

For charts, prefer:

- CSS
- SVG
- lightweight custom components

unless a chart library clearly saves time.

Do not install a large UI framework merely for convenience.

Do NOT introduce:

```text
Next.js
Redux
Three.js
Deck.gl
Material UI
Ant Design
Tailwind
Framer Motion
```

unless the repository already uses one or there is a clear project requirement.

The hackathon UI needs stability more than framework complexity.

---

# PHASE 1C — CREATE FRONTEND STRUCTURE

Target approximately:

```text
frontend/
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   │
│   ├── components/
│   │   ├── layout/
│   │   ├── map/
│   │   ├── incidents/
│   │   ├── forecast/
│   │   ├── plans/
│   │   ├── recommendation/
│   │   └── metrics/
│   │
│   ├── pages/
│   │   └── ControlRoom.tsx
│   │
│   ├── data/
│   │   ├── mock/
│   │   └── adapters/
│   │
│   ├── hooks/
│   │
│   ├── services/
│   │   ├── api.ts
│   │   └── websocket.ts
│   │
│   ├── state/
│   │
│   ├── types/
│   │   └── ui.ts
│   │
│   ├── utils/
│   │
│   └── styles/
│
├── public/
├── tests/
├── package.json
└── README.md
```

Do not over-componentize.

---

# PHASE 1D — CONTRACT ADAPTER

Create a thin adapter layer:

```text
src/data/adapters/
```

The purpose is to transform shared domain data into UI-oriented structures without modifying contracts.

Example:

```text
MobilityState
     ↓
roadRenderFeatures
```

or:

```text
SimulationResult[]
     ↓
comparisonRows
```

Keep adapter functions pure.

---

# PHASE 1E — LOAD MOCK CONTRACT DATA

Use:

```text
contracts/examples/mobility_state.json
contracts/examples/incident.json
contracts/examples/candidate_plan.json
contracts/examples/plan_estimate.json
contracts/examples/simulation_result.json
contracts/examples/recommendation.json
```

Do NOT manually recreate these objects.

Create a mock data loader.

The frontend must be able to boot with:

```text
VITE_DATA_MODE=mock
```

or equivalent.

---

# PHASE 1F — FRONTEND DOCTOR

Provide an easy command or script to confirm:

```text
Node working
TypeScript working
Vite working
shared contract imports working
mock JSON loading
```

---

# PHASE 1 COMPLETION CHECKLIST

- [ ] Repository inspected.
- [ ] Git status inspected.
- [ ] Node/npm verified.
- [ ] Shared TypeScript contracts found.
- [ ] Frontend project starts.
- [ ] TypeScript compiles.
- [ ] MapLibre dependency available.
- [ ] Mock contract data loads.
- [ ] No shared contract modified.
- [ ] No backend/AI/simulation logic implemented.
- [ ] Directory structure exists.

At completion report:

1. environment,
2. dependencies,
3. files created,
4. contract version,
5. test/build results,
6. blockers.

Then STOP.

---

# PROMPT 2 — BUILD THE MOSAIC CONTROL-ROOM SHELL & DESIGN SYSTEM

Continue as Role 4.

Frontend foundation works.

Now build the **single primary operator screen**.

Do NOT create many pages.

The hackathon must revolve around one control room.

---

# CORE LAYOUT

Build approximately:

```text
┌──────────────────────────────────────────────────────────────┐
│ MOSAIC         CITY STATUS       POLICY       CONNECTION    │
├──────────────────┬─────────────────────────┬─────────────────┤
│ NETWORK STATUS   │                         │ FORECAST /      │
│                  │                         │ PROPAGATION     │
│ Speed            │                         │                 │
│ Delay            │        LIVE MAP         │ J7 now         │
│ Queue            │                         │ J8 +4m         │
│ Bus              │                         │ J11 +7m        │
│                  │                         │                 │
├──────────────────┼─────────────────────────┼─────────────────┤
│ INCIDENT         │ CANDIDATE PLANS         │ WHY?            │
│                  │                         │                 │
│ Railway/Accident │ A                       │ Recommendation  │
│                  │ B                       │ reasoning       │
│ Status           │ C                       │                 │
│                  │                         │                 │
├──────────────────┴─────────────────────────┴─────────────────┤
│ BASELINE vs MOSAIC KPI STRIP                               │
└──────────────────────────────────────────────────────────────┘
```

This is a conceptual guide, not pixel-perfect requirement.

---

# DESIGN PRINCIPLES

The UI should feel like:

```text
traffic operations software
```

not:

```text
consumer navigation app
```

Use:

- restrained visual hierarchy,
- clear cards,
- readable typography,
- high information density without clutter,
- clear state colors,
- explicit labels.

Avoid:

```text
excessive gradients
glassmorphism everywhere
huge hero headings
gaming-style neon
too many animations
marketing landing-page layout
```

---

# COLOR SEMANTICS

Define semantic CSS variables.

Examples:

```text
normal
warning
critical
safe
rejected
selected
unknown
```

Do not scatter raw colors through components.

For the map and status panels use consistent semantics.

---

# CORE COMPONENTS

Create at minimum:

```text
AppHeader
NetworkStatusPanel
MapPanel
ForecastPanel
IncidentPanel
CandidatePlansPanel
RecommendationPanel
MetricsStrip
```

They can display mock data initially.

---

# STATUS STATES

UI must visually support:

```text
NORMAL
INCIDENT
ANALYZING
SIMULATING
SAFE_TO_ACT
NEEDS_REVIEW
REJECTED
INSUFFICIENT_CONFIDENCE
```

These are frontend presentation states.

Do not invent new backend enums unless necessary.

Map domain statuses into presentation states in adapters.

---

# MOCK STORY MODE

Create a deterministic local UI progression for development:

```text
NORMAL
   ↓
INCIDENT
   ↓
FORECASTING
   ↓
PLANS_GENERATED
   ↓
SIMULATING
   ↓
RECOMMENDATION
```

This is only for UI development/demo fallback.

Clearly isolate it under mock mode.

Do not mix mock timing logic into live backend mode.

---

# RESPONSIVE TARGET

Primary target:

```text
1366×768
1920×1080
```

desktop/laptop.

The project does NOT need a mobile interface.

At narrower widths, avoid complete breakage, but desktop control-room experience has priority.

---

# ACCESSIBILITY BASICS

Include:

```text
keyboard focus
meaningful buttons
status text in addition to color
sufficient contrast
```

Do not rely solely on red/green differentiation.

---

# COMPLETION CHECKLIST

- [ ] Single control-room screen exists.
- [ ] Header works.
- [ ] Network panel works.
- [ ] Map placeholder works.
- [ ] Forecast placeholder works.
- [ ] Incident panel works.
- [ ] Candidate-plan panel works.
- [ ] Recommendation panel works.
- [ ] KPI strip works.
- [ ] Mock progression works.
- [ ] Desktop layout stable.
- [ ] No backend dependencies required yet.
- [ ] TypeScript build passes.

Then STOP.

---

# PROMPT 3 — LIVE MOBILITY MAP & NETWORK VISUALIZATION

Continue as Role 4.

Control-room shell exists.

Now make the **map the visual center of MOSAIC**.

Use MapLibre GL JS.

Do not attempt 3D city visualization.

---

# PART A — MAP SETUP

Create:

```text
components/map/MobilityMap.tsx
```

The map must support:

```text
road segments
junction markers
incident marker
impact zone
propagation highlighting
bus marker/route
route-guidance overlay
```

Do not animate thousands of individual cars.

That is unnecessary and potentially expensive.

---

# PART B — ROAD GEOMETRY INPUT

The frozen `MobilityState` contains road IDs/metrics but may not contain geometry.

Therefore support a separate static geometry/config artifact supplied by Role 1/Role 3.

Create a frontend internal format such as:

```text
network_geometry.geojson
```

with properties:

```text
edge_id
junction IDs where useful
```

This is not a new MOSAIC domain contract.

It is visualization metadata.

Use mock GeoJSON until Role 1 exports real network geometry.

---

# PART C — EDGE COLORING

Render road segments according to mobility state.

At minimum distinguish:

```text
normal
moderate
congested
severe
```

Derive rendering status from existing values such as:

```text
occupancy_ratio
queue_length_vehicles
speed_mps
```

Keep thresholds centralized in UI config.

Do not invent backend congestion scores if they are not provided.

---

# PART D — INCIDENT VISUALIZATION

Support:

```text
RAILWAY_CLOSURE
ACCIDENT
```

Primary visual distinction:

### Railway

show:

```text
crossing location
gate state
queue-affected corridor
```

### Accident

show:

```text
incident edge
capacity-loss corridor
```

---

# PART E — IMPACT ZONE

Role 2 may later provide impact-zone information through backend events outside the six core objects.

Build map support for:

```text
highlighted affected edges
```

without coupling to a specific transport shape yet.

Create an internal UI type:

```text
ImpactZoneView
```

not a shared contract.

---

# PART F — PROPAGATION

Build visualization capable of showing:

```text
J7 NOW
 ↓
J8 predicted +4 min
 ↓
J11 predicted +7 min
```

Possible visual approaches:

- dashed directional edges,
- numbered markers,
- progressively highlighted corridors,
- timeline labels.

Keep it readable.

Do not create distracting continuous animation.

---

# PART G — BUS

Render:

```text
bus route
current bus position if geometry/data available
delay
passenger count estimate
```

The bus is important because MOSAIC optimizes people movement, not only cars.

---

# PART H — SELECTIVE ROUTE GUIDANCE

When a CandidatePlan is selected, show:

```text
original affected corridor
alternate route
target diversion %
```

Example label:

```text
8% guided via Alternate B
```

Do not visualize as if every driver is forced onto that path.

---

# PART I — MAP LEGEND

Include a compact legend.

A judge must immediately understand:

```text
red road = congestion
dashed route = guidance
highlight = impact zone
bus icon = transit
incident marker = disruption
```

---

# COMPLETION CHECKLIST

- [ ] MapLibre initializes.
- [ ] Network geometry renders.
- [ ] Edge state colors update.
- [ ] Railway incident renders.
- [ ] Accident incident renders.
- [ ] Impact zone can render.
- [ ] Propagation can render.
- [ ] Bus route renders.
- [ ] Route-guidance overlay renders.
- [ ] Legend exists.
- [ ] No huge vehicle animation load.
- [ ] Map remains performant with frequent state updates.

Then STOP.

---

# PROMPT 4 — SCENARIO CONTROLS & SIGNATURE RAILWAY / ACCIDENT EXPERIENCE

Continue as Role 4.

Map works.

Now implement the UI interaction through which judges trigger the two locked MOSAIC scenarios.

---

# IMPORTANT

Scenario controls create canonical:

```text
Incident
```

objects or send parameters that Role 3 turns into canonical Incident objects.

Follow the actual backend contract.

Do not redefine the schema.

---

# PART A — SCENARIO CONTROL PANEL

Create compact controls:

```text
NORMAL TRAFFIC
RAILWAY CROSSING
ACCIDENT
RESET
```

Optional P1 later:

```text
DEMAND SURGE
```

Do not add weather/emergency unless instructed later.

---

# PART B — RAILWAY SCENARIO UX

This is MOSAIC's primary signature demo.

The visual sequence should support:

```text
TRAIN APPROACHING
       ↓
GATE CLOSING
       ↓
GATE CLOSED
       ↓
QUEUE GROWING
       ↓
PROPAGATION DETECTED
       ↓
PLAN ANALYSIS
       ↓
GATE OPENING
       ↓
RELEASE WAVE
       ↓
RECOVERY
```

Display useful values when available:

```text
Gate closes in: 72s
Expected closure: 180s
Current queue: 31 vehicles
Queue reaches J7 in: 2m 40s
```

Do not fabricate values in live mode.

Use mock values only in mock/demo fallback mode.

---

# RELEASE WAVE

Build a prominent visual state for:

# POST-GATE RELEASE WAVE

When gate reopens:

```text
queued vehicles discharge
        ↓
downstream junction at risk
```

Visually show the downstream corridor becoming temporarily stressed.

This is a major judge moment.

---

# PART C — ACCIDENT SCENARIO UX

Provide a controlled incident dialog/panel.

Inputs may include, according to frozen contract:

```text
capacity reduction
duration
duration uncertainty
lanes blocked
severity
```

Do not add vehicle computer vision.

Possible preset:

```text
Truck rollover
2 lanes blocked
60% capacity loss
Expected 30 min
±10 min uncertainty
```

If the shared contract does not include a friendly label like "Truck rollover", keep it as presentation-only metadata.

---

# PART D — CURRENT INCIDENT PANEL

Display:

```text
type
severity
location
start
capacity reduction
expected duration
uncertainty
current phase/status
```

Use clear human-readable formatting.

Convert seconds to minutes only for display.

Never mutate underlying values.

---

# PART E — RESET

Reset must cleanly restore:

```text
incident state
selected plan
comparison
recommendation
propagation overlays
```

in mock mode.

In live mode, call backend reset/scenario endpoint once available.

---

# COMPLETION CHECKLIST

- [ ] Railway trigger works in mock mode.
- [ ] Railway lifecycle visually understandable.
- [ ] Gate states visible.
- [ ] Queue growth visible.
- [ ] Release-wave state visible.
- [ ] Accident trigger works.
- [ ] Accident parameters visible.
- [ ] Reset works.
- [ ] Canonical Incident shape respected.
- [ ] No fake values leak into live mode.

Then STOP.

---

# PROMPT 5 — FORECAST, PROPAGATION & CANDIDATE PLAN VISUALIZATION

Continue as Role 4.

Scenario controls work.

Now visualize the intelligence before SUMO validation.

The judge must understand:

```text
WHAT WILL HAPPEN?
and
WHAT CAN WE DO?
```

---

# PART A — FORECAST PANEL

Create:

```text
components/forecast/ForecastPanel.tsx
```

Show:

```text
NOW
T+5
T+10
T+15
```

For each horizon display concise information such as:

```text
congested roads
predicted queue
risk level
affected junction
```

Do not overwhelm the judge with raw tables.

---

# PART B — PROPAGATION TIMELINE

Show the spread sequence.

Example:

```text
J7        NOW      Critical
J8        +4m      High
J11       +7m      Moderate
Bus A     +9m      +5.2 min delay
```

This should be synchronized with map highlights.

---

# PART C — CANDIDATE PLAN CARDS

Render canonical:

```text
CandidatePlan
+
PlanEstimate
```

together.

Each plan card should show:

```text
Plan ID
Intervention level

Signal changes
Selective guidance %
Transit priority

Predicted:
Person delay
Bus delay
Queue
Spillback risk
Utilization

Surrogate confidence
```

---

# PART D — FEASIBILITY

Clearly distinguish:

```text
FEASIBLE
INFEASIBLE
```

For rejected/infeasible plans show reason.

Example:

```text
Plan B
REJECTED BEFORE SUMO

Alternate corridor estimated above safe capacity.
```

This is important because it visually proves MOSAIC does not simulate every possible plan.

---

# PART E — PARETO PRUNING

Visualize early Pareto pruning simply.

Do NOT teach judges multiobjective mathematics.

Possible labels:

```text
Shortlisted
Dominated
Infeasible
Held due to uncertainty
```

When hovered/expanded:

```text
Plan D was dominated by Plan C on estimated delay,
queue, and intervention magnitude.
```

---

# PART F — TOP 2–3

The shortlisted plans should become visually prominent.

Example:

```text
3 / 8 plans sent to digital twin
```

This communicates computational efficiency.

---

# PART G — SURROGATE VS SUMO DISTINCTION

Before SUMO:

label values:

```text
AI ESTIMATE
```

After SUMO:

label:

```text
DIGITAL-TWIN RESULT
```

Never visually blur the two.

This is central to MOSAIC's credibility.

---

# COMPLETION CHECKLIST

- [ ] 5/10/15 forecast visible.
- [ ] Propagation timeline visible.
- [ ] Map synchronized with propagation.
- [ ] Candidate plans render.
- [ ] PlanEstimate renders.
- [ ] Feasibility reason renders.
- [ ] Pareto-pruned state renders.
- [ ] Top finalists obvious.
- [ ] Surrogate estimate distinguished from SUMO result.
- [ ] Low surrogate confidence has a visual state.

Then STOP.

---

# PROMPT 6 — COUNTERFACTUAL, ROBUSTNESS, PARETO FRONTIER & SAFE-TO-ACT UI

Continue as Role 4.

Pre-SUMO planning visualization works.

Now build the heart of the judge demonstration.

The judge must see:

> **A solution can look good locally and still be rejected because it creates downstream harm.**

---

# PART A — COUNTERFACTUAL TEST PANEL

For each finalist show:

```text
EXPECTED
STRESS
LOW COMPLIANCE
```

status.

Example:

```text
PLAN C

Expected        PASS
Stress          PASS
Low compliance  PASS

Robustness 3/3
```

versus:

```text
PLAN B

Expected        PASS
Stress          FAIL
Low compliance  FAIL

Robustness 1/3
```

---

# PART B — SIMULATION STATUS

While backend evaluates:

```text
Plan C — Expected        complete
Plan C — Stress          running
Plan C — Low compliance  queued
```

Do not display meaningless loading spinners.

Show what MOSAIC is testing.

---

# PART C — BEFORE VS AFTER

For selected/final plans compare against baseline.

At minimum:

```text
person delay
average travel time
bus delay
max queue
recovery time
route guidance %
```

Example:

```text
Person delay
Baseline   1,820 sec
Plan C     1,522 sec
           ↓16.4%
```

Do not invent percentages.

Use backend Recommendation/SimulationResult data.

---

# PART D — HARMFUL PLAN REJECTION

This is one of the most important components.

Create a visually strong rejection card.

Example:

```text
PLAN B

Travel time          -21% ✅
Main corridor queue  -34% ✅

BUT

Alternate corridor load   +37% ❌
Stress spillback            FAIL ❌

REJECTED
```

Use explicit language:

> **Local improvement creates downstream congestion.**

This should be possible to understand in seconds.

---

# PART E — FINAL PARETO FRONTIER

Build a simple frontier visualization.

Do not create a mathematically dense scientific plot.

Possible axes:

```text
x = intervention magnitude
y = mobility improvement
```

or a compact trade-off comparison table.

Show only actual final non-dominated plans.

Example:

```text
PLAN C
better person delay

PLAN F
less intervention + better bus delay
```

Explain:

> Both are valid trade-offs. MOSAIC now applies operational policy and chooses the minimum robust intervention.

---

# PART F — POLICY

Display current:

```text
BALANCED
TRANSIT_PRIORITY
EMERGENCY
```

Only show modes actually supported by backend.

For MVP default to:

```text
BALANCED
```

Do not create fake policy logic in frontend.

The backend decides.

---

# PART G — RECOMMENDATION PANEL

Render canonical:

```text
Recommendation
```

Prominently display:

```text
SAFE TO ACT
recommended plan
robustness
expected improvement
intervention magnitude
```

Then:

# WHY THIS PLAN?

Use:

```text
Recommendation.reasons[]
```

Example:

```text
✓ No downstream spillback
✓ Transit remains within policy
✓ Passed all stress scenarios
✓ Smallest intervention among robust Pareto plans
```

---

# PART H — OTHER STATUSES

Implement strong UI states for:

```text
REJECTED
NEEDS_REVIEW
INSUFFICIENT_CONFIDENCE
```

Example:

```text
INSUFFICIENT CONFIDENCE

MOSAIC will not recommend an intervention
because current state confidence is below the
operational threshold.
```

That makes the system look safer, not weaker.

---

# COMPLETION CHECKLIST

- [ ] Expected/Stress/Low-compliance visible.
- [ ] Robustness visible.
- [ ] Simulation progress understandable.
- [ ] Baseline comparison works.
- [ ] Harmful-plan rejection clear.
- [ ] Final Pareto view works.
- [ ] Policy visible.
- [ ] Recommendation renders.
- [ ] WHY reasons render.
- [ ] REJECTED state works.
- [ ] NEEDS_REVIEW works.
- [ ] INSUFFICIENT_CONFIDENCE works.

Then STOP.

---

# PROMPT 7 — BACKEND REST + WEBSOCKET INTEGRATION

Continue as Role 4.

All frontend features work against frozen mock data.

Now replace mocks with Role 3 integration while retaining mock mode as fallback.

Do NOT redesign the UI.

---

# FIRST — AUDIT ROLE 3 BACKEND

Inspect:

```text
backend/
API documentation
FastAPI OpenAPI
WebSocket event envelope
CONTRACTS.md
```

Do not assume endpoint names.

Use what Role 3 actually implemented.

---

# PART A — DATA MODES

Support:

```text
MOCK
LIVE
```

Example environment variable:

```text
VITE_MOSAIC_MODE=mock
VITE_MOSAIC_MODE=live
```

In mock mode:

```text
contracts/examples + demo fixtures
```

In live mode:

```text
FastAPI + WebSocket
```

Never mix live and fake metrics silently.

Display a small:

```text
DEMO DATA
```

indicator in mock mode if useful.

---

# PART B — API SERVICE

Implement:

```text
services/api.ts
```

Centralize requests.

Do not put `fetch()` calls inside random components.

Use typed request/response handling.

Likely operations may include:

```text
health
scenario injection
scenario reset
analysis start
counterfactual run
```

Use actual backend endpoints.

---

# PART C — WEBSOCKET CLIENT

Implement:

```text
services/websocket.ts
```

Consume Role 3's frozen event envelope.

Expected event types:

```text
MOBILITY_STATE
INCIDENT
CANDIDATE_PLAN
PLAN_ESTIMATE
SIMULATION_RESULT
RECOMMENDATION
```

Do not rename them.

---

# PART D — LIVE STATE STORE

Implement a small frontend state layer.

Use:

```text
React context/reducer
```

or a similarly lightweight mechanism.

Do not install Redux unless project complexity genuinely requires it.

State may contain:

```text
latest MobilityState
active Incident
CandidatePlans
PlanEstimates
SimulationResults
Recommendation
connection status
analysis phase
selected plan
```

Keep server truth separate from UI-only selection state.

---

# PART E — UPDATE FREQUENCY

MobilityState may update frequently.

Do not force the entire React tree to rerender every simulation step.

Optimize:

```text
map source updates
derived memoized values
component boundaries
```

If backend sends very high-frequency state:

throttle rendering while preserving latest data.

Do not discard important events.

---

# PART F — CONNECTION STATES

Display:

```text
CONNECTED
RECONNECTING
OFFLINE
```

If WebSocket drops:

```text
retain last known state
show connection warning
attempt controlled reconnect
```

Do not crash the application.

---

# PART G — CONTRACT VALIDATION

TypeScript does not perform runtime validation automatically.

Where practical, sanity-check required fields at adapter boundaries.

Do not add a huge validation dependency unless necessary.

Malformed messages should:

```text
log useful error
skip invalid update
keep app alive
```

---

# PART H — MOCK FALLBACK

If backend fails during the hackathon:

the team must be able to launch:

```text
mock demo mode
```

and still demonstrate the entire product story.

This is a **demo fail-safe**, not a replacement for integration.

Do not hide from judges that it is a scenario replay if live services are unavailable.

---

# COMPLETION CHECKLIST

- [ ] Backend API inspected.
- [ ] Actual endpoints used.
- [ ] WebSocket envelope used exactly.
- [ ] MOCK mode works.
- [ ] LIVE mode works.
- [ ] MobilityState streams.
- [ ] Incident updates.
- [ ] CandidatePlan updates.
- [ ] PlanEstimate updates.
- [ ] SimulationResult updates.
- [ ] Recommendation updates.
- [ ] Reconnect behavior works.
- [ ] High-frequency updates do not freeze UI.
- [ ] Backend failure does not crash application.
- [ ] Mock fallback remains available.

Then STOP.

---

# PROMPT 8 — DEMO HARDENING, PERFORMANCE, TESTING & FINAL ROLE 4 HANDOFF

Continue as Role 4.

The full frontend works with live integration.

This phase is **hardening only**.

Do not add new features.

---

# PART A — LOCK THE JUDGE DEMO

Create a documented demo flow around the railway scenario.

Target approximately:

```text
0:00
Normal city

0:15
Train approaching

0:30
Gate closure predicted

0:45
Queue grows

1:00
Propagation visible

1:10
6–10 plans generated

1:20
Weak plans removed

1:30
Top 2–3 simulated

1:45
Aggressive plan rejected

2:00
Minimum robust plan recommended

2:15
Gate opens

2:25
Release wave appears

2:35
Downstream coordination

2:45
Baseline vs MOSAIC result
```

Actual timing may depend on live implementation.

Create:

```text
frontend/DEMO_RUNBOOK.md
```

---

# PART B — PRIMARY DEMO MESSAGE

The UI must naturally support this explanation:

> “The fastest local solution is not always the best city-wide solution.”

The rejection view must visibly prove this.

---

# PART C — PERFORMANCE PROFILE

Measure:

```text
initial load time
map update latency
WebSocket rendering frequency
memory growth during 5–10 minute demo
interaction responsiveness
```

Do not guess.

Record:

```text
frontend/PERFORMANCE.md
```

---

# PART D — RENDERING OPTIMIZATION

Specifically inspect:

```text
MapLibre source recreation
large GeoJSON updates
unnecessary React rerenders
candidate-list rerenders
simulation-result accumulation
WebSocket update storms
```

Optimize only measured issues.

---

# PART E — ERROR BOUNDARIES

The UI must survive:

```text
backend unavailable
WebSocket disconnect
missing map geometry
malformed event
missing Recommendation
incomplete SimulationResults
low confidence
all plans rejected
```

A missing panel must not blank the entire dashboard.

---

# PART F — EMPTY / LOADING STATES

Every major component requires useful states.

Do not show:

```text
undefined
NaN
empty blank box
```

Examples:

```text
Awaiting mobility state...
No active incident
Forecast not yet available
3 plans awaiting digital-twin validation
No safe intervention found
```

---

# PART G — ACCESSIBILITY PASS

Check:

```text
keyboard navigation
focus visibility
button labels
contrast
not relying only on red/green
status icons + text
```

---

# PART H — DEMO RESOLUTION

Verify:

```text
1366×768
1920×1080
```

Ensure no important decision panel sits below the fold at standard hackathon projector/laptop resolution.

---

# PART I — NO DEV NOISE

Before final delivery:

remove or hide:

```text
debug buttons
placeholder text
console spam
fake lorem ipsum
unused demo components
test-only panels
```

Do not remove useful diagnostics needed by developers; gate them behind development mode.

---

# PART J — FRONTEND TESTS

At minimum test:

## Contract rendering

- [ ] MobilityState.
- [ ] Incident.
- [ ] CandidatePlan.
- [ ] PlanEstimate.
- [ ] SimulationResult.
- [ ] Recommendation.

## Scenario

- [ ] Railway lifecycle.
- [ ] Accident lifecycle.
- [ ] Reset.

## Decision

- [ ] rejected plan.
- [ ] Safe-to-Act plan.
- [ ] Needs Review.
- [ ] Insufficient Confidence.

## Integration

- [ ] WebSocket reconnect.
- [ ] malformed event ignored safely.
- [ ] mock mode.
- [ ] live mode.

## Build

```text
npm run build
```

must pass.

---

# PART K — ROLE 4 HANDOFF

Create:

```text
frontend/ROLE4_HANDOFF.md
```

Include:

# Role

```text
Frontend & Product/Demo Engineer
```

# Inputs consumed

```text
MobilityState
Incident
CandidatePlan
PlanEstimate
SimulationResult
Recommendation
```

# Output created

User/scenario interactions may create/send:

```text
Incident
scenario-control requests
human approval UI actions
```

according to Role 3 backend API.

---

# START COMMAND

Document exact:

```text
npm install
npm run dev
```

or repository equivalents.

---

# ENVIRONMENT VARIABLES

Document:

```text
backend URL
WebSocket URL
mock/live mode
map configuration
```

Never commit secrets.

---

# KEY COMPONENTS

List exact file paths for:

```text
map
scenario controls
forecast
plan cards
Pareto view
recommendation
metrics
WebSocket
```

---

# DEMO FALLBACK

Explain exactly how to start mock replay mode if live integration fails.

---

# LIMITATIONS

Be explicit.

Examples:

```text
Road network geometry is demo-scale.
Mock mode is scenario playback.
Frontend does not execute traffic control.
MOSAIC recommendations originate from backend intelligence.
```

---

# INTEGRATION READINESS

Only report:

```text
ROLE 4 STATUS:
READY FOR HACKATHON DEMO
```

when:

```text
build passes
live integration works
mock fallback works
railway demo works
```

Otherwise report:

```text
BLOCKED
```

and explain exactly why.

---

# FINAL ROLE 4 DEFINITION OF DONE

Role 4 is complete only when:

- [ ] Shared contracts untouched.
- [ ] React + TypeScript + Vite app works.
- [ ] MapLibre map works.
- [ ] Network geometry renders.
- [ ] Mobility road states render.
- [ ] Railway incident renders.
- [ ] Accident incident renders.
- [ ] Impact zone renders.
- [ ] Propagation renders.
- [ ] Bus route/status renders.
- [ ] Selective route guidance renders.
- [ ] 5/10/15 forecast renders.
- [ ] Candidate plans render.
- [ ] Plan estimates render.
- [ ] Feasibility rejection renders.
- [ ] Pareto pruning state renders.
- [ ] Top 2–3 finalists clear.
- [ ] Expected/Stress/Low-compliance results render.
- [ ] Robustness renders.
- [ ] Harmful plan rejection is obvious.
- [ ] Final Pareto trade-offs render.
- [ ] Recommendation reasons render.
- [ ] Safe-to-Act state renders.
- [ ] Rejected state renders.
- [ ] Needs Review renders.
- [ ] Insufficient Confidence renders.
- [ ] Baseline vs MOSAIC metrics render.
- [ ] Railway release-wave demo works.
- [ ] Mock mode works.
- [ ] Live mode works.
- [ ] WebSocket reconnect works.
- [ ] Desktop resolution stable.
- [ ] `npm run build` passes.
- [ ] Demo runbook exists.
- [ ] Role 4 handoff exists.

---

# STRICT NON-GOALS FOR ROLE 4

Do NOT implement:

```text
SUMO
TraCI
libsumo
XGBoost
traffic forecasting algorithms
propagation algorithms
Pareto mathematics
minimum-intervention selector
signal safety logic
traffic rerouting logic
FastAPI backend
database
authentication
computer vision
LLM traffic controller
mobile application
```

Do not move business logic into the frontend just because backend integration is unfinished.

Use mock contract data until the backend is ready.

---

# FINAL PRODUCT PRINCIPLES FOR ROLE 4

## Principle 1 — Show the consequence, not the algorithm

A judge does not need to understand XGBoost internals.

They need to see:

```text
Plan B fixes Road A
but overloads Road B
→ REJECTED
```

---

## Principle 2 — The map tells the story

Use the map to show:

```text
where problem starts
where it spreads
which route is guided
where a new bottleneck would appear
```

---

## Principle 3 — Distinguish prediction from verification

Clearly label:

```text
AI ESTIMATE
```

versus:

```text
SUMO DIGITAL-TWIN RESULT
```

---

## Principle 4 — Rejection is a feature

Do not visually hide rejected plans.

One of MOSAIC's strongest selling points is that it refuses a locally attractive but globally harmful intervention.

---

## Principle 5 — Uncertainty should be visible

Show:

```text
Expected
Stress
Low compliance
```

rather than giving one overconfident number.

---

## Principle 6 — Safety should look intentional

`NEEDS_REVIEW` and `INSUFFICIENT_CONFIDENCE` are not errors.

They demonstrate that MOSAIC does not force an intervention when evidence is weak.

---

## Principle 7 — One control room

Do not make judges navigate across many routes/pages.

The decision loop should remain visible in one primary interface.

---

# FINAL RESPONSE AFTER ROLE 4 COMPLETION

Do not just say “done.”

Return:

## 1. Repository audit

What frontend structure existed before your work.

## 2. Files created/modified

Concise tree.

## 3. Contract confirmation

Confirm:

```text
MOSAIC-CONTRACT-v1.0
```

was not changed.

## 4. Frontend functionality status

Report separately:

```text
Map
Railway scenario
Accident scenario
Forecast
Propagation
Candidate plans
Counterfactuals
Pareto
Recommendation
Metrics
```

## 5. Data modes

Report:

```text
MOCK: WORKING / BLOCKED
LIVE: WORKING / BLOCKED
```

## 6. Backend integration

Show:

```text
REST endpoint status
WebSocket status
reconnect status
```

## 7. Performance

Real measured rendering/update results.

## 8. Build/tests

Show:

```text
npm run build
```

result and any test results.

## 9. Demo status

State whether the full railway demo flow can be performed.

## 10. Limitations

Be explicit.

## 11. Git status

List modified/untracked files.

## 12. Suggested commit

```text
feat: implement MOSAIC control-room frontend and demo flow
```

Do not push unless explicitly instructed.

Then STOP.