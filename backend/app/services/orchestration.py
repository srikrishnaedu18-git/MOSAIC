"""Object movement across frozen simulation, intelligence, and UI boundaries."""

from dataclasses import dataclass, field

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult
from intelligence import IntelligencePipeline, NetworkTopology


@dataclass
class OrchestrationState:
    mobility_state: MobilityState | None = None
    incident: Incident | None = None
    candidates: list[CandidatePlan] = field(default_factory=list)
    estimates: list[PlanEstimate] = field(default_factory=list)
    finalists: list[CandidatePlan] = field(default_factory=list)
    simulation_results: list[SimulationResult] = field(default_factory=list)
    recommendation: Recommendation | None = None


class MosaicOrchestrator:
    """Coordinates existing Role 1/2 APIs without implementing their algorithms."""

    def __init__(self) -> None:
        self.state = OrchestrationState()
        self.pipeline = IntelligencePipeline(NetworkTopology(
            downstream_edges={"E12": ("E6",)},
            alternate_routes={"E12": ("ALT_ROUTE_01", "ALT_ROUTE_02")},
        ))

    def reset(self) -> None:
        self.state = OrchestrationState()

    def set_incident(self, incident: Incident) -> Incident:
        self.state.incident = incident
        self.state.candidates.clear(); self.state.estimates.clear(); self.state.finalists.clear()
        self.state.simulation_results.clear(); self.state.recommendation = None
        return incident

    def set_mobility(self, mobility: MobilityState) -> MobilityState:
        if self.state.incident and mobility.scenario_id != self.state.incident.scenario_id:
            raise ValueError("MobilityState and active Incident scenario_id must match")
        self.state.mobility_state = mobility
        return mobility

    def analyze(self) -> tuple[list[CandidatePlan], list[PlanEstimate], list[CandidatePlan]]:
        if not self.state.mobility_state or not self.state.incident:
            raise ValueError("MobilityState and Incident are required before analysis")
        output = self.pipeline.analyze(self.state.mobility_state, self.state.incident)
        self.state.candidates = output.candidates
        self.state.estimates = output.estimates
        self.state.finalists = output.finalists
        return output.candidates, output.estimates, output.finalists

    def decide(self, results: list[SimulationResult]) -> Recommendation:
        if not self.state.mobility_state or not self.state.incident:
            raise ValueError("MobilityState and Incident are required before decision")
        if not self.state.candidates:
            self.analyze()
        self.state.simulation_results = results
        output = self.pipeline.decide(self.state.mobility_state, self.state.incident, results)
        assert output.recommendation is not None
        self.state.recommendation = output.recommendation
        return output.recommendation


orchestrator = MosaicOrchestrator()
