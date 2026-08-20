# Role 3 Integration Surface

The backend moves only `MOSAIC-CONTRACT-v1.0` objects. Role 1 and Role 2 retain all
simulation and decision algorithms.

## Runtime sequence

1. `POST /api/v1/incidents` with canonical `Incident`.
2. Role 1 posts `MobilityState` to `POST /api/v1/mobility-state`.
3. `POST /api/v1/analysis` invokes the Role 2 public pipeline and returns canonical
   `CandidatePlan[]`, `PlanEstimate[]`, and the 1–3 finalists.
4. Role 1 runs finalists under all three `FutureType` values and posts the canonical list
   to `POST /api/v1/simulation-results`.
5. Role 2 applies safety, policy, robustness, Pareto, and minimum-intervention gates; the
   endpoint returns canonical `Recommendation`.
6. `POST /api/v1/reset` clears the in-memory session.

Every accepted or produced domain object is broadcast at `/ws` using the frozen envelope:

```json
{"event_type": "INCIDENT", "payload": {"schema_version": "1.0"}}
```

Clients reconnect without losing the server's in-memory session. Persistence, auth,
automatic SUMO process execution, and human approval/apply actions remain outside this
integration skeleton.
