# MOSAIC Integration Runbook

## Prerequisites

- Python 3.11 target (the current development host uses 3.13).
- Node 20+ and npm.
- For live Role 1: native `sumo` on `PATH`, plus `traci` and `sumolib`.
- The repository root must be the backend working directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r simulation/requirements.txt -r intelligence/requirements.txt
cd frontend && npm install && cd ..
```

## Modes and environment

```text
MOSAIC_MODE=mock|live
MOSAIC_SIMULATION_MODE=mock|live
MOSAIC_INTELLIGENCE_MODE=mock|live
MOSAIC_SIMULATION_TIMEOUT_SEC=180
MOSAIC_AI_TIMEOUT_SEC=30
MOSAIC_UI_UPDATE_INTERVAL_SEC=0.5
MOSAIC_SHADOW_MODE=true
MOSAIC_CORS_ORIGINS=http://127.0.0.1:5173
```

Role adapters can be switched independently. `MOSAIC_MODE` supplies the fallback for both
adapter-specific settings. Mock objects are contract-valid and the doctor endpoint labels
them `MOCK`; they are never presented as live SUMO/AI output.

Frontend variables are documented in `frontend/.env.example`.

## Start order

Mock full-stack fallback:

```bash
MOSAIC_MODE=mock .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
cd frontend
VITE_MOSAIC_MODE=live npm run dev
```

Live Role 2 with mock Role 1:

```bash
MOSAIC_SIMULATION_MODE=mock MOSAIC_INTELLIGENCE_MODE=live \
  .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Full live mode requires native SUMO:

```bash
MOSAIC_MODE=live .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

## Health and API sequence

```bash
curl http://127.0.0.1:8000/api/v1/health/doctor
curl http://127.0.0.1:8000/api/v1/state
```

The operator flow is:

1. `POST /api/v1/scenarios/incident` with canonical `Incident`.
2. `POST /api/v1/analysis/start`; retain its `run_id`.
3. Observe `/ws` or `GET /api/v1/analysis/status`.
4. Read `GET /api/v1/recommendation`.
5. Approve only its plan using `POST /api/v1/control/approve`, or reject it with
   `POST /api/v1/control/reject`.
6. `POST /api/v1/scenarios/reset` cancels/invalidates the run and clears all session data.

WebSocket reconnects receive a complete current snapshot. `WORKFLOW_STATUS` events are
backend-only transport messages; the six canonical domain event names remain unchanged.

## Railway demo

Select **Railway** in the live frontend. The backend obtains `MobilityState`, emits six
candidates and estimates, sends the actual adapter finalists through all three futures,
emits every `SimulationResult`, asks Role 2 for the final decision, and waits for human
approval. In mock simulation mode the sequence is a labeled deterministic replay. Native
SUMO provides gate lifecycle/release-wave observations when installed.

## Accident demo

Select **Accident**. The frontend sends the canonical 60% capacity-loss, two-lane,
30-minute ±10-minute preset. The same workflow and uncertainty matrix execute without a
separate backend schema.

## Reliability and troubleshooting

- `409`: workflow precondition or stale/wrong approval run ID.
- `422`: contract validation failure; correct the canonical input.
- Workflow `FAILED`: inspect `GET /api/v1/state.error`; no result is fabricated.
- Simulation doctor `DOWN`: install native SUMO and verify `sumo --version`.
- WebSocket loss: the frontend reconnects and the server replays current state.
- Reset during work cancels the task and increments the session generation, preventing old
  results from entering the next scenario.
- XGBoost pickle compatibility warning: retrain/export models with the installed XGBoost
  version before production; the canonical output remains validated.

No database, authentication, real infrastructure control, or container orchestration is
part of this hackathon path.
