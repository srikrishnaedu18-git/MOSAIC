# MOSAIC Railway Demo Runbook

Start with `VITE_MOSAIC_MODE=mock npm run dev`, open the control room, and press **Railway**.
Mock mode is visibly marked `DEMO DATA` and advances deterministically every three seconds.

| Time | Operator action / screen story |
| --- | --- |
| 0:00 | Show normal network and explain people-first mobility metrics. |
| 0:15 | Press Railway: train approaches and the crossing incident is located at E12/J7. |
| 0:30 | Gate timing and expected 180-second closure become visible. |
| 0:45 | Forecast shows queue growth at NOW, +5, +10, and +15 minutes. |
| 1:00 | Propagation visibly reaches J8, J11, then Bus A. |
| 1:10 | Six candidate plans appear; distinguish `AI ESTIMATE` from simulation truth. |
| 1:20 | Point out infeasible Plan E and dominated/uncertain candidates. |
| 1:30 | Three finalists show Expected, Stress, and Low-compliance tests. |
| 1:45 | Select Plan B: local delay improves, but stress spillback causes rejection. |
| 2:00 | Select Plan C: safe 3/3, on final frontier, minimum robust intervention. |
| 2:15 | Recommendation reasons and 8% selective guidance—not forced rerouting. |
| 2:25 | `POST-GATE RELEASE WAVE` appears; downstream coordination is explicit. |
| 2:45 | Close on Baseline vs MOSAIC metrics and the judge line. |

Primary message: **The fastest local solution is not always the best city-wide solution.**

Use **Reset** to restore all incident, selection, recommendation, and overlay state. The
Accident preset demonstrates two blocked lanes, 60% capacity loss, 30-minute duration,
and ±10-minute uncertainty using the canonical `Incident` shape.
