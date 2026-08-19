"""End-to-end orchestration for the Role 2 boundary."""

from dataclasses import dataclass, field

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult

from .candidates import generate_candidates
from .decision import DecisionConfig, recommend
from .forecast import EdgeForecast, ImpactZone, dynamic_impact_zone, forecast_state
from .surrogate import estimate_plans, pareto_prune


@dataclass(frozen=True)
class NetworkTopology:
    downstream_edges: dict[str, tuple[str, ...]] = field(default_factory=dict)
    alternate_routes: dict[str, tuple[str, ...]] = field(default_factory=dict)


@dataclass(frozen=True)
class PipelineConfig:
    horizons_sec: tuple[int, ...] = (300, 600, 900)
    candidate_limit: int = 8
    finalists_limit: int = 3
    decision: DecisionConfig = DecisionConfig()


@dataclass(frozen=True)
class IntelligenceOutput:
    forecasts: list[EdgeForecast]
    impact_zone: ImpactZone
    candidates: list[CandidatePlan]
    estimates: list[PlanEstimate]
    finalists: list[CandidatePlan]
    recommendation: Recommendation | None


class IntelligencePipeline:
    def __init__(self, topology: NetworkTopology | None = None, config: PipelineConfig | None = None,
                 estimator=None):
        self.topology = topology or NetworkTopology()
        self.config = config or PipelineConfig()
        self.estimator = estimator

    def analyze(self, state: MobilityState, incident: Incident) -> IntelligenceOutput:
        """Create plans and estimates ready to hand to Role 1 for simulation."""
        if state.scenario_id != incident.scenario_id:
            raise ValueError("MobilityState and Incident scenario_id must match")
        forecasts = forecast_state(state, incident, self.config.horizons_sec)
        zone = dynamic_impact_zone(state, incident, forecasts, self.topology.downstream_edges)
        candidates = generate_candidates(
            state, incident, zone, self.topology.alternate_routes, self.config.candidate_limit
        )
        estimates = (self.estimator(state, incident, candidates) if self.estimator
                     else estimate_plans(state, incident, candidates))
        frontier_ids = {item.plan_id for item in pareto_prune(estimates)}
        finalists = [plan for plan in candidates if plan.plan_id in frontier_ids]
        finalists.sort(key=lambda plan: (plan.intervention_level, plan.plan_id))
        finalists = finalists[: self.config.finalists_limit]
        return IntelligenceOutput(forecasts, zone, candidates, estimates, finalists, None)

    def decide(
        self,
        state: MobilityState,
        incident: Incident,
        simulation_results: list[SimulationResult],
    ) -> IntelligenceOutput:
        """Run analysis and consume Role 1 counterfactuals to decide."""
        output = self.analyze(state, incident)
        decision = recommend(incident, output.candidates, output.estimates, simulation_results, self.config.decision)
        return IntelligenceOutput(
            output.forecasts,
            output.impact_zone,
            output.candidates,
            output.estimates,
            output.finalists,
            decision,
        )
