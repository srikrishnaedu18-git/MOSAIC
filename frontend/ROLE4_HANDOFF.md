# Role 4 Handoff

## Role

Frontend & Product/Demo Engineer.

## Inputs consumed

`MobilityState`, `Incident`, `CandidatePlan`, `PlanEstimate`, `SimulationResult`, and
`Recommendation` from `../contracts/types.ts` (`MOSAIC-CONTRACT-v1.0`).

## Outputs

Scenario controls send canonical `Incident` requests and start a guarded analysis in live
mode. Approval/rejection references the backend `run_id` and evaluated recommendation;
the frontend never sends an arbitrary plan or executes traffic control.

## Start

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Use `npm run doctor` for TypeScript, Vite, fixture imports, adapters, and state tests.

## Environment

- `VITE_MOSAIC_MODE=mock|live`
- `VITE_API_URL=http://127.0.0.1:8000`
- `VITE_WS_URL=ws://127.0.0.1:8000/ws`

No secrets are required. The map uses bundled demo-scale GeoJSON and a network-free base.

## Key components

- Map: `src/components/map/MobilityMap.tsx`
- Scenarios: `src/components/incidents/ScenarioControls.tsx`
- Forecast: `src/components/forecast/ForecastPanel.tsx`
- Plans: `src/components/plans/CandidatePlansPanel.tsx`
- Counterfactual/Pareto: `src/components/plans/CounterfactualPanel.tsx`, `ParetoPanel.tsx`
- Recommendation: `src/components/recommendation/RecommendationPanel.tsx`
- Metrics: `src/components/metrics/MetricsStrip.tsx`
- REST/WebSocket: `src/services/api.ts`, `src/services/websocket.ts`

## Demo fallback

Set `VITE_MOSAIC_MODE=mock`, restart Vite, and press **Railway**. The header says `DEMO
DATA`; the full narrative is a transparent deterministic scenario replay. See
`DEMO_RUNBOOK.md`.

## Limitations

- Road geometry is demo-scale visualization metadata, not a domain contract.
- Mock mode is scenario playback; live values are never silently supplemented with mocks.
- The frontend does not forecast, simulate, rank, reroute, or control signals.
- Recommendations originate from backend intelligence.
- Presentation-laptop visual and 5–10 minute memory QA remains necessary.

## Integration readiness

Role 4 is connected to Role 3 REST, WebSocket progress, scenario/reset, and approval APIs.
Final presentation-laptop visual and native-SUMO acceptance QA remain.
