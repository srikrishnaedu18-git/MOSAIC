# Intelligence / Role 2

Role 2 implements the locked MOSAIC decision pipeline while importing every shared
domain object from `contracts`. It does not modify or duplicate the frozen contracts.

## Implemented flow

1. Confidence-aware 5/10/15-minute forecasts and dynamic impact-zone detection.
2. Bounded stable-ID intervention generation and conservative feasibility screening.
3. Fast surrogate estimates and multi-objective Pareto pruning to 2-3 SUMO finalists.
4. `EXPECTED`, `STRESS`, and `LOW_COMPLIANCE` counterfactual consumption.
5. Hard safety, policy, robustness, final Pareto, and Minimum Robust Intervention gates.

The repository now includes 30 real SUMO-labelled records under `intelligence/data` and
five trained XGBoost 3.2 models under `intelligence/models/xgboost`. End-to-end integration
loads these models automatically. The deterministic estimator remains a fallback when
model artifacts are unavailable; estimates are never treated as SUMO truth.

Dataset records contain canonical inputs/targets, lifecycle events, diagnostics, and
5/10/15-minute snapshots. `intelligence.dataset.generate_dataset` creates more records;
`intelligence.training.train_xgboost` retrains models and writes held-out MAE metadata.

## Usage

```python
from intelligence import IntelligencePipeline, NetworkTopology

pipeline = IntelligencePipeline(NetworkTopology(
    downstream_edges={"E12": ("E13", "E14")},
    alternate_routes={"E12": ("ALT_ROUTE_01", "ALT_ROUTE_02")},
))

analysis = pipeline.analyze(mobility_state, incident)
# Send analysis.finalists to Role 1; expose analysis.candidates and analysis.estimates.

completed = pipeline.decide(mobility_state, incident, simulation_results)
recommendation = completed.recommendation
```

`decide` refuses safe-to-act when required uncertainty runs are missing. Selection uses
no weighted score: hard constraints, policy, robustness, Pareto dominance, then minimum
intervention are applied in locked order. Run the complete suite with `pytest`.
