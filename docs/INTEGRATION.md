# Role 3 Integration Surface

The backend moves only `MOSAIC-CONTRACT-v1.0` objects. Role 1 and Role 2 retain all
simulation and decision algorithms.

## Runtime sequence

1. `POST /api/v1/scenarios/incident` with canonical `Incident`.
2. `POST /api/v1/analysis/start` launches one guarded run.
3. The configured Role 1 adapter obtains `MobilityState`.
4. The Role 2 adapter emits canonical candidates, estimates, and 1–3 finalists.
5. Role 1 runs each finalist under all three `FutureType` values.
6. Role 2 applies safety, policy, robustness, Pareto, and minimum intervention.
7. The backend stores/broadcasts `Recommendation` and waits for explicit approval/rejection.
8. `POST /api/v1/scenarios/reset` cancels and clears the in-memory session.

Every accepted or produced domain object is broadcast at `/ws` using the frozen envelope:

```json
{"event_type": "INCIDENT", "payload": {"schema_version": "1.0"}}
```

Clients reconnect and receive the full current snapshot. See `INTEGRATION_RUNBOOK.md` for
adapter modes, control endpoints, failure behavior, and demo commands.
