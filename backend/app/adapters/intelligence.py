"""Role 2 adapter; forecasting and decision internals remain Role 2-owned."""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from contracts import CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult


@dataclass(frozen=True)
class AnalysisOutput:
    candidates: list[CandidatePlan]
    estimates: list[PlanEstimate]
    finalists: list[CandidatePlan]


class IntelligenceAdapter(Protocol):
    mode: str
    async def generate_and_screen_plans(self, state: MobilityState, incident: Incident) -> AnalysisOutput: ...
    async def recommend(self, state: MobilityState, incident: Incident, results: list[SimulationResult]) -> Recommendation: ...
    def health(self) -> tuple[str, str | None]: ...


class MockIntelligenceAdapter:
    mode = "MOCK"
    def __init__(self, examples: Path | None = None) -> None:
        self.examples = examples or Path(__file__).parents[3] / "contracts" / "examples"
        self._analysis: AnalysisOutput | None = None

    async def generate_and_screen_plans(self, state: MobilityState, incident: Incident) -> AnalysisOutput:
        base_plan = CandidatePlan.model_validate_json((self.examples / "candidate_plan.json").read_text())
        base_estimate = PlanEstimate.model_validate_json((self.examples / "plan_estimate.json").read_text())
        candidates = [base_plan.model_copy(update={"plan_id": f"{incident.incident_id}_L{level}", "incident_id": incident.incident_id, "intervention_level": level}) for level in range(6)]
        estimates = [base_estimate.model_copy(update={"plan_id": plan.plan_id, "intervention": base_estimate.intervention.model_copy(update={"reroute_ratio": min(.2, .02 * plan.intervention_level)})}) for plan in candidates]
        self._analysis = AnalysisOutput(candidates, estimates, candidates[:3])
        await asyncio.sleep(0)
        return self._analysis

    async def recommend(self, state: MobilityState, incident: Incident, results: list[SimulationResult]) -> Recommendation:
        if not self._analysis:
            await self.generate_and_screen_plans(state, incident)
        base = Recommendation.model_validate_json((self.examples / "recommendation.json").read_text())
        selected = self._analysis.finalists[0]
        return base.model_copy(update={"incident_id": incident.incident_id, "recommended_plan_id": selected.plan_id, "pareto_frontier_plan_ids": [plan.plan_id for plan in self._analysis.finalists[:2]], "operational_policy": incident.operational_policy})
    def health(self) -> tuple[str, str | None]: return "MOCK", "Contract-valid deterministic replay"


class LiveIntelligenceAdapter:
    mode = "LIVE"
    def __init__(self) -> None:
        from intelligence import IntelligencePipeline, NetworkTopology
        self.pipeline = IntelligencePipeline(NetworkTopology(
            downstream_edges={"E12": ("E6",)}, alternate_routes={"E12": ("ALT_ROUTE_01", "ALT_ROUTE_02")},
        ))
        self._analysis: AnalysisOutput | None = None

    async def generate_and_screen_plans(self, state: MobilityState, incident: Incident) -> AnalysisOutput:
        # Role 2's pre-analysis is CPU-bounded but intentionally short; keeping it direct
        # avoids thread-runtime incompatibilities in restricted hackathon environments.
        output = self.pipeline.analyze(state, incident)
        self._analysis = AnalysisOutput(
            [CandidatePlan.model_validate(value) for value in output.candidates],
            [PlanEstimate.model_validate(value) for value in output.estimates],
            [CandidatePlan.model_validate(value) for value in output.finalists],
        )
        return self._analysis

    async def recommend(self, state: MobilityState, incident: Incident, results: list[SimulationResult]) -> Recommendation:
        output = self.pipeline.decide(state, incident, results)
        if output.recommendation is None:
            raise ValueError("Role 2 returned no Recommendation")
        return Recommendation.model_validate(output.recommendation)
    def health(self) -> tuple[str, str | None]:
        try:
            import intelligence  # noqa: F401
            return "OK", None
        except ImportError as exc:
            return "DOWN", str(exc)
