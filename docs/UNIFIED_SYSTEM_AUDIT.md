# MOSAIC Unified System Audit

## Result

All four role implementations are connected through the six frozen v1.0 contracts. Both
railway and accident scenarios complete the loop from incident ingestion through human
approval. Mock mode is the fast fallback; live mode runs Role 1 SUMO and Role 2's trained
XGBoost surrogate. The frozen contract files were not changed during integration.

## Unified architecture

```text
Role 4 React control room
  REST commands + validated WebSocket events
                  |
Role 3 FastAPI orchestration/state/approval
        |                         |
Role 1 SUMO adapter        Role 2 intelligence adapter
MobilityState              forecast + impact zone
SimulationResult           CandidatePlan + PlanEstimate
        \                         /
         3 finalists x 3 uncertain futures
              safety -> Pareto -> policy
                     Recommendation
                          |
                   human approve/reject
```

The canonical cross-role objects remain `MobilityState`, `Incident`, `CandidatePlan`,
`PlanEstimate`, `SimulationResult`, and `Recommendation`. Forecast and impact-zone data
are internal analysis context, not additions to the frozen contract.

## Role audit

| Role | Implemented evidence | Status |
|---|---|---|
| 1 — Simulation | SUMO network/routes, railway lifecycle, accident capacity loss, signal/routing/transit actions, person-aware metrics, three uncertain futures, deterministic batches | Complete |
| 2 — Intelligence | 5/10/15-minute forecast, impact propagation, six escalating candidates including L0, feasibility/confidence gates, trained XGBoost, finalists, hard safety, Pareto and minimum-robust policy | Complete |
| 3 — Integration | Adapters, state ownership, REST/WS, idempotent workflow, timeouts/failures, reconnect replay, human approval/rejection, mock/live modes | Complete |
| 4 — Product | Control room, live impact map, scenario controls, candidate status, forecasts, three-future validation, Pareto decision and baseline comparison | Complete |

Baseline L0 is generated and evaluated. The plan's optional "Baseline 1" competent non-AI
controller is not a separately named benchmark. It is a future comparative-evaluation
enhancement, not a blocker for the required four-role workflow.

## Integration corrections

- Fixed live Role 1 imports for normal Uvicorn startup.
- Connected Role 2 forecasts and impact zones through state, WebSocket replay, forecast
  cards, propagation view, and map highlighting.
- Loaded the trained XGBoost artifact in the live Role 2 adapter.
- Propagated real finalist IDs and removed `PLAN_B/C/F` assumptions from live views.
- Selected the real recommendation in UI state and used the real L0 result as baseline.
- Added payload-level WebSocket validation.
- Split mobility acquisition from AI timing.
- Made SUMO installable without sudo through `eclipse-sumo`.

## Install and run

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r simulation/requirements.txt -r intelligence/requirements.txt
cd frontend && npm install && cd ..
```

Fast full-stack demo, in two terminals:

```bash
MOSAIC_MODE=mock .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

```bash
cd frontend
VITE_MOSAIC_MODE=live npm run dev
```

Open `http://127.0.0.1:5173`, choose **Railway** or **Accident**, wait for the
recommendation, inspect all three futures, and approve or reject. Reset before switching.

Full native mode:

```bash
PATH="$PWD/.venv/bin:$PATH" MOSAIC_MODE=live \
  .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

On the reference host, the full native 3-by-3 counterfactual batch took about 190 seconds,
so the default live simulation timeout is 300 seconds. Mock mode remains near-instant.

Role 2 live with fast Role 1 replay:

```bash
MOSAIC_SIMULATION_MODE=mock MOSAIC_INTELLIGENCE_MODE=live \
  .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Check `http://127.0.0.1:8000/api/v1/health/doctor` first. `OK/LIVE` is a real
module, `MOCK` is a labeled deterministic adapter, and `DOWN` identifies a missing
runtime. OpenAPI is at `http://127.0.0.1:8000/docs`.

## Verification

```bash
.venv/bin/pytest -q backend/tests intelligence/tests
PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest -q simulation/tests
cd frontend && npm test -- --run && npm run build
```

Expected result: 41 backend/intelligence tests, 9 real SUMO tests, and 15 frontend tests
pass; the production build completes. XGBoost may warn that the checked-in pickle came
from an older version. It loads and validates, but should be re-exported in native model
format before production.

## Scenario checklist

1. **Normal:** no incident, nominal map, no recommendation.
2. **Railway:** closure, propagation, six candidates, three finalists, nine SUMO results,
   release wave, safe recommendation, human decision.
3. **Accident:** capacity loss and blocked lanes, the same uncertainty/safety gates, and
   a human decision.
4. **Uncertainty:** EXPECTED, STRESS, and LOW COMPLIANCE exist for each finalist; a missing
   or unsafe future prevents `SAFE_TO_ACT`.
5. **Minimum intervention:** L0 exists and the choice is on the Pareto frontier.
6. **Resilience:** reconnect replays state; wrong approval returns 409; reset invalidates
   stale work; malformed input returns 422 or is ignored on WebSocket.
7. **Shadow safety:** approval is recorded but does not control infrastructure while
   `MOSAIC_SHADOW_MODE=true`.
