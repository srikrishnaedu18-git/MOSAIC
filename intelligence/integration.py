"""End-to-end Role 2 + Role 1 orchestration entry point for Role 3."""

from dataclasses import dataclass
from pathlib import Path

from contracts import Incident, MobilityState, Recommendation, SimulationResult
from simulation.src.mosaic_sim.runner import run_counterfactual_batch

from .pipeline import IntelligenceOutput, IntelligencePipeline, NetworkTopology
from .surrogate import XGBoostSurrogate


@dataclass(frozen=True)
class EndToEndResult:
    intelligence: IntelligenceOutput
    simulations: list[SimulationResult]
    recommendation: Recommendation


def run_end_to_end(state: MobilityState, incident: Incident, seed: int = 42) -> EndToEndResult:
    topology = NetworkTopology(
        downstream_edges={"E12": ("E6",)},
        alternate_routes={"E12": ("ALT_ROUTE_01", "ALT_ROUTE_02")},
    )
    model_dir = Path(__file__).parent / "models" / "xgboost"
    estimator = XGBoostSurrogate(model_dir) if (model_dir / "metadata.json").exists() else None
    pipeline = IntelligencePipeline(topology, estimator=estimator)
    analysis = pipeline.analyze(state, incident)
    simulations = run_counterfactual_batch(incident, analysis.finalists, seed)
    completed = pipeline.decide(state, incident, simulations)
    assert completed.recommendation is not None
    return EndToEndResult(completed, simulations, completed.recommendation)
