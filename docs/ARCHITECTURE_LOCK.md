# MOSAIC v4 Architecture Lock

## Definition

MOSAIC is a propagation-aware urban mobility decision system that tests candidate
interventions before acting and selects the minimum robust intervention that resolves a
disruption without creating unacceptable downstream harm.

## Locked pipeline

```text
Real/simulated mobility input → Mobility State Graph + confidence
→ 5/10/15-minute forecast → Propagation Engine → Dynamic Impact Zone
→ Candidate Generator (6–10 actions: signal, selective route guidance, transit priority)
→ Fast Feasibility Gate → AI Impact Surrogate (XGBoost)
→ Conservative ε-Pareto pruning → Top 2–3
→ SUMO counterfactual validation (expected, stress, low-compliance)
→ Robust Metrics → Hard Safety Gate → Final Pareto Frontier
→ Policy Constraints → Minimum Robust Intervention → Safe-to-Act
→ Human Approval → Shadow/apply action → Observe and recalibrate
```

Pareto is an internal pruning and trade-off tool, not the innovation or final selector.
When it cannot identify one solution, selection order is: hard constraints, operational
policy, robustness requirement, then minimum intervention. No arbitrary weighted score
is permitted.

## Defended technical innovations

1. **Propagation-Aware Control** — forecast how queues and congestion spread across
   connected roads, focus reasoning on the dynamic impact zone, and avoid downstream harm.
2. **Counterfactual Intervention Screening** — cheaply reject infeasible or dominated
   candidates, then test only the most promising plans in SUMO across uncertain futures.
3. **Minimum Robust Intervention** — among policy-compliant, safe, robust Pareto plans,
   choose the smallest action that reliably resolves the disruption.

## MVP scenarios

- **Railway crossing:** forecast closure and queue growth, divert before the last useful
  point, coordinate signals for closure and the signature post-opening release wave, and
  measure network recovery.
- **Accident/capacity loss:** accept incident characteristics as input, model capacity and
  clearance uncertainty, forecast propagation, stress-test interventions, and recommend
  the minimum robust response.

## Primary intervention levers

- Signal timing adjustments identified by stable junction and phase IDs.
- Selective route guidance with bounded diversion ratios.
- Transit priority by stable route ID.

## Explicit non-goals

- No YOLO/CCTV implementation.
- No multi-agent RL.
- No blockchain.
- No generic chatbot.
- No autonomous city control.
- No full-city continuous microsimulation.
- No arbitrary weighted decision score.
- No complicated deployment infrastructure.

The MVP is also not a navigation application, a generic smart-city platform, or a
traffic-light timer. Architecture changes require a genuine implementation blocker and
explicit review; preference or local convenience is not sufficient.
