"""Role 1 adapter; SUMO internals never escape this module."""

import asyncio
import shutil
from pathlib import Path
from typing import Protocol

from contracts import CandidatePlan, FutureType, Incident, MobilityState, SimulationResult


class SimulationAdapter(Protocol):
    mode: str
    async def get_mobility_state(self, incident: Incident) -> MobilityState: ...
    async def run_counterfactual_batch(self, incident: Incident, plans: list[CandidatePlan], seed: int) -> list[SimulationResult]: ...
    async def reset(self) -> None: ...
    async def apply_plan(self, incident: Incident, plan: CandidatePlan) -> MobilityState | None: ...
    def health(self) -> tuple[str, str | None]: ...


class MockSimulationAdapter:
    mode = "MOCK"
    def __init__(self, examples: Path | None = None) -> None:
        self.examples = examples or Path(__file__).parents[3] / "contracts" / "examples"

    async def get_mobility_state(self, incident: Incident) -> MobilityState:
        state = MobilityState.model_validate_json((self.examples / "mobility_state.json").read_text())
        return state.model_copy(update={"scenario_id": incident.scenario_id})

    async def run_counterfactual_batch(self, incident: Incident, plans: list[CandidatePlan], seed: int) -> list[SimulationResult]:
        base = SimulationResult.model_validate_json((self.examples / "simulation_result.json").read_text())
        results = []
        for plan in plans:
            for index, future in enumerate(FutureType):
                level_relief = plan.intervention_level * 55
                metrics = base.metrics.model_copy(update={
                    "total_person_delay_sec": max(650, base.metrics.total_person_delay_sec + 300 - level_relief + index * 45),
                    "max_queue_vehicles": max(8, base.metrics.max_queue_vehicles + 8 - plan.intervention_level * 2 + index),
                    "route_guidance_ratio": sum(action.target_diversion_ratio for action in plan.route_guidance),
                })
                results.append(base.model_copy(update={
                    "simulation_id": f"MOCK_{plan.plan_id}_{future.value}_{seed}",
                    "plan_id": plan.plan_id, "future_type": future, "metrics": metrics,
                }))
        await asyncio.sleep(0)
        return results

    async def reset(self) -> None: await asyncio.sleep(0)
    async def apply_plan(self, incident: Incident, plan: CandidatePlan) -> MobilityState | None:
        return await self.get_mobility_state(incident)
    def health(self) -> tuple[str, str | None]: return "MOCK", "Contract-valid deterministic replay"


class LiveSimulationAdapter:
    mode = "LIVE"
    async def get_mobility_state(self, incident: Incident) -> MobilityState:
        from simulation.src.mosaic_sim import get_mobility_state
        result = await asyncio.to_thread(get_mobility_state, None, 120, incident.scenario_id, False)
        return MobilityState.model_validate(result)

    async def run_counterfactual_batch(self, incident: Incident, plans: list[CandidatePlan], seed: int) -> list[SimulationResult]:
        from simulation.src.mosaic_sim import run_counterfactual_batch
        values = await asyncio.to_thread(run_counterfactual_batch, incident, plans, seed)
        return [SimulationResult.model_validate(value) for value in values]

    async def reset(self) -> None: await asyncio.sleep(0)  # Role 1 runs isolated processes per call.
    async def apply_plan(self, incident: Incident, plan: CandidatePlan) -> MobilityState | None:
        # Shadow application validates the evaluated plan by replaying EXPECTED in SUMO.
        from simulation.src.mosaic_sim import run_counterfactual
        await asyncio.to_thread(run_counterfactual, incident, plan, FutureType.EXPECTED)
        return await self.get_mobility_state(incident)
    def health(self) -> tuple[str, str | None]:
        if not shutil.which("sumo"):
            return "DOWN", "Native SUMO binary not found on PATH"
        try:
            import traci  # noqa: F401
            return "OK", None
        except ImportError as exc:
            return "DOWN", str(exc)
