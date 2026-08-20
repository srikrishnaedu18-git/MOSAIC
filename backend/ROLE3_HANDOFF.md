# Role 3 Final Handoff

## Role

Backend / Orchestration / Integration Lead.

## Contracts

`MOSAIC-CONTRACT-v1.0` remains unchanged. Every cross-role payload is one of the six
canonical Pydantic models; workflow, approval, health, and run state are backend-only.

## Responsibilities implemented

- Typed REST state, scenario, analysis, recommendation, reset, and control endpoints.
- Multi-client WebSocket events, failed-client isolation, throttled mobility updates, and
  reconnect snapshot replay.
- Async-safe in-memory state, stable `run_id`, transition validation, duplicate-run guard,
  cancellation generation, and measured timings.
- Independently configurable mock/live Role 1 and Role 2 adapters.
- Full incident → state → plans/estimates → 3×N simulation → recommendation workflow.
- Explicit human approval/rejection and default shadow mode; arbitrary untested plans fail.
- Safe timeout/module-failure handling and structured workflow logs.
- Module doctor status at `GET /api/v1/health/doctor`.

## Live integration status

```text
Simulation: BLOCKED — adapter is complete; native SUMO binary is absent on this host.
Intelligence: READY — Role 2 public pipeline imports and emits canonical outputs.
Frontend: READY — REST, WebSocket workflow events, reconnect, scenario start, reset,
          recommendation, approval, and rejection are wired; final projector visual QA remains.
```

## Full demo status

```text
Railway mock full stack: PASS
Accident mock full stack: PASS
Railway native SUMO: BLOCKED by missing executable
Accident native SUMO: BLOCKED by missing executable
```

## Mock fallback

```bash
MOSAIC_MODE=mock .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
cd frontend && VITE_MOSAIC_MODE=live npm run dev
```

This uses the real backend workflow with explicitly labeled contract-shaped mock adapters,
not the frontend-only replay.

## Performance

The state endpoint exposes per-run `timings_sec`. Final localhost acceptance measured:

```text
Mock AI pre-analysis: 0.00698 s
Mock simulation batch (9 results): 0.00122 s
Mock final decision: 0.00082 s
Mock total workflow: 0.01485 s
REST/WebSocket/approval client wall time: 0.3717 s
Live Role 2 + mock Role 1 total workflow: 0.00462 s
```

These are orchestration/mock timings and must not be presented as native SUMO performance.

## Known limitations

- Native SUMO is not installed on the current machine.
- State is intentionally in-memory and supports one active control-room session.
- Shadow mode does not imply real traffic-light control.
- Live apply replays the evaluated plan inside SUMO; no physical integration exists.
- High-frequency mobility publisher is available, but Role 1's current public API produces
  snapshots/runs rather than a continuous iterator.
- Final 1366×768/1920×1080 visual and long-duration memory QA requires a browser/presentation laptop.

See `docs/INTEGRATION_RUNBOOK.md` for complete startup and troubleshooting instructions.
