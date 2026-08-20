# MOSAIC v4

MOSAIC (Mobility Orchestration, Simulation & Adaptive Intervention Controller) predicts
disruption propagation, tests candidate responses under uncertainty, and recommends the
minimum robust intervention that is safe and policy compliant. This repository implements
the frozen contracts, SUMO twin, AI pipeline, backend orchestration, and control room.

## Architecture and ownership

The locked flow is mobility state → forecast/propagation/impact zone → candidate screening
→ SUMO counterfactuals → safety and Pareto gates → policy → Minimum Robust Intervention →
human approval. See `docs/ARCHITECTURE_LOCK.md`.

- Person 1: simulation, producing `MobilityState` and `SimulationResult`.
- Person 2: AI/decision, producing `CandidatePlan`, `PlanEstimate`, and `Recommendation`.
- Person 3: shared contracts, API transport, orchestration, and integration.
- Person 4: frontend built first against shared TypeScript types and JSON examples.

## Repository structure

```text
contracts/     Canonical Python schemas, TypeScript mirror, examples, governance
backend/       Minimal FastAPI integration skeleton and tests
simulation/    Simulation engineer handoff only
intelligence/  AI/decision engineer handoff only
frontend/      Frontend engineer handoff only
docs/          Architecture lock and team handoff
```

## Local setup

Python 3.11 is the project target.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r simulation/requirements.txt -r intelligence/requirements.txt
cd frontend && npm install && cd ..
```

Run the API from the repository root:

```bash
uvicorn backend.app.main:app --reload
curl http://127.0.0.1:8000/api/v1/health
curl http://127.0.0.1:8000/api/v1/contracts/version
```

Typed validation endpoints are available at
`POST /api/v1/contracts/validate/incident` and
`POST /api/v1/contracts/validate/candidate-plan`. Interactive OpenAPI documentation is at
`/docs`.

Role 3 integration uses `POST /api/v1/scenarios/incident`, `/analysis/start`, and
`/control/approve|reject`, with state at `GET /api/v1/state` and canonical events at `/ws`.
Run `GET /api/v1/health/doctor` before a demo. Start verification from the root-level
`INTEGRATION_RUNBOOK.md` and `UNIFIED_SYSTEM_AUDIT.md` files.

## Contract freeze warning

**MOSAIC-CONTRACT-v1.0 is frozen.** `contracts/schemas.py` is the Python source of truth.
Do not rename or locally duplicate shared fields, change units or semantics, or edit the
TypeScript mirror independently. Read `contracts/CONTRACTS.md` before integration work.
