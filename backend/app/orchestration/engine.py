"""Guarded end-to-end execution across Role 1 and Role 2 adapters."""

import asyncio
import logging
import time
import uuid

from contracts import Incident, RecommendationStatus, WebSocketEventType
from backend.app.adapters import LiveIntelligenceAdapter, LiveSimulationAdapter, MockIntelligenceAdapter, MockSimulationAdapter
from backend.app.config import Settings, settings
from backend.app.internal.models import ApprovalDecision, ApprovalRecord, WorkflowEvent, WorkflowState
from backend.app.orchestration.state_machine import ensure_transition
from backend.app.services.state_store import StateStore, state_store
from backend.app.websocket.hub import EventHub, event_hub
from backend.app.websocket.publisher import EventPublisher, event_publisher

logger = logging.getLogger("mosaic.workflow")


class WorkflowEngine:
    def __init__(self, store: StateStore, hub: EventHub, simulation, intelligence, config: Settings = settings, publisher: EventPublisher | None = None) -> None:
        self.store, self.hub = store, hub
        self.simulation, self.intelligence, self.config = simulation, intelligence, config
        self.publisher = publisher or EventPublisher(hub, config.mobility_broadcast_interval_sec)
        self._task: asyncio.Task | None = None
        self._guard = asyncio.Lock()

    async def create_incident(self, incident: Incident) -> Incident:
        await self.cancel_and_reset()
        await self.store.start_incident(incident)
        await self.publisher.incident(incident)
        await self._progress(WorkflowState.INCIDENT_ACTIVE, "Incident accepted")
        return incident

    async def start(self) -> str:
        async with self._guard:
            snapshot = await self.store.snapshot()
            if self._task and not self._task.done():
                if snapshot.run_id:
                    return snapshot.run_id
                raise RuntimeError("analysis is already running")
            if not snapshot.incident:
                raise ValueError("Incident is required before analysis")
            run_id = f"RUN_{uuid.uuid4().hex[:12].upper()}"
            generation = self.store.generation
            await self.store.mutate(run_id=run_id, error=None, timings_sec={})
            self._task = asyncio.create_task(self._execute(run_id, generation), name=run_id)
            return run_id

    async def wait(self) -> None:
        if self._task:
            await self._task

    async def cancel_and_reset(self) -> None:
        async with self._guard:
            if self._task and not self._task.done():
                self._task.cancel()
                try: await self._task
                except asyncio.CancelledError: pass
            self._task = None
            await self.simulation.reset()
            await self.store.reset()

    async def _execute(self, run_id: str, generation: int) -> None:
        started = time.perf_counter()
        snapshot = await self.store.snapshot()
        incident = snapshot.incident
        assert incident is not None
        try:
            await self._transition(WorkflowState.ANALYZING, "Obtaining current mobility state", run_id)
            phase = time.perf_counter()
            mobility = await asyncio.wait_for(self.simulation.get_mobility_state(incident), self.config.simulation_timeout_sec)
            self._ensure_current(run_id, generation)
            await self.store.mutate(mobility_state=mobility)
            await self.publisher.mobility(mobility, force=True)

            mobility_latency = time.perf_counter() - phase
            phase = time.perf_counter()
            analysis = await asyncio.wait_for(self.intelligence.generate_and_screen_plans(mobility, incident), self.config.intelligence_timeout_sec)
            self._ensure_current(run_id, generation)
            ai_latency = time.perf_counter() - phase
            await self.store.mutate(candidates=analysis.candidates, estimates=analysis.estimates, finalists=analysis.finalists, analysis_context=analysis.context, timings_sec={"mobility_state": mobility_latency, "ai_pre_analysis": ai_latency})
            await self.hub.publish("ANALYSIS_CONTEXT", analysis.context)
            for plan in analysis.candidates: await self.publisher.candidate(plan)
            for estimate in analysis.estimates: await self.publisher.estimate(estimate)
            await self._transition(WorkflowState.PLANS_READY, f"{len(analysis.candidates)} plans generated; {len(analysis.candidates)-len(analysis.finalists)} removed; {len(analysis.finalists)} sent to digital twin", run_id, finalist_plan_ids=[plan.plan_id for plan in analysis.finalists])

            await self._transition(WorkflowState.SIMULATING, f"Running {len(analysis.finalists) * 3} counterfactuals", run_id)
            phase = time.perf_counter()
            results = await asyncio.wait_for(self.simulation.run_counterfactual_batch(incident, analysis.finalists, 42), self.config.simulation_timeout_sec)
            self._ensure_current(run_id, generation)
            simulation_latency = time.perf_counter() - phase
            timings = dict((await self.store.snapshot()).timings_sec); timings["simulation_batch"] = simulation_latency
            await self.store.mutate(simulation_results=results, timings_sec=timings)
            for result in results:
                await self.publisher.simulation_result(result)
                await self._progress(WorkflowState.SIMULATING, f"{result.plan_id} {result.future_type.value} complete", run_id, result.plan_id)

            await self._transition(WorkflowState.DECIDING, "Applying robustness, safety, policy, and minimum-intervention gates", run_id)
            phase = time.perf_counter()
            recommendation = await asyncio.wait_for(self.intelligence.recommend(mobility, incident, results), self.config.intelligence_timeout_sec)
            self._ensure_current(run_id, generation)
            decision_latency = time.perf_counter() - phase
            timings = dict((await self.store.snapshot()).timings_sec)
            timings.update({"ai_final_decision": decision_latency, "total_workflow": time.perf_counter() - started})
            await self.store.mutate(recommendation=recommendation, timings_sec=timings)
            await self.publisher.recommendation(recommendation)
            await self._transition(WorkflowState.RECOMMENDATION_READY, "Recommendation ready", run_id)
            target = WorkflowState.AWAITING_APPROVAL if recommendation.status == RecommendationStatus.SAFE_TO_ACT else WorkflowState.COMPLETED
            await self._transition(target, "Human approval required" if target == WorkflowState.AWAITING_APPROVAL else "No executable recommendation", run_id)
        except asyncio.CancelledError:
            logger.info("workflow_cancelled run_id=%s incident_id=%s", run_id, incident.incident_id)
            raise
        except Exception as exc:
            if self.store.generation == generation:
                await self.store.mutate(workflow_state=WorkflowState.FAILED, error=f"{type(exc).__name__}: {exc}")
                await self._progress(WorkflowState.FAILED, f"Workflow failed safely: {type(exc).__name__}", run_id)
            logger.exception("workflow_failed run_id=%s incident_id=%s module=orchestration error=%s", run_id, incident.incident_id, exc)

    async def approve(self, run_id: str, plan_id: str, note: str | None) -> ApprovalRecord:
        snapshot = await self.store.snapshot()
        if snapshot.run_id != run_id or snapshot.workflow_state != WorkflowState.AWAITING_APPROVAL:
            raise ValueError("run is not awaiting approval")
        if not snapshot.recommendation or snapshot.recommendation.recommended_plan_id != plan_id:
            raise ValueError("only the evaluated recommended plan may be approved")
        plan = next((item for item in snapshot.candidates if item.plan_id == plan_id), None)
        if plan is None or not any(result.plan_id == plan_id for result in snapshot.simulation_results):
            raise ValueError("plan has not been evaluated")
        record = ApprovalRecord(run_id=run_id, recommended_plan_id=plan_id, decision=ApprovalDecision.APPROVE, operator_note=note, shadow_mode=self.config.shadow_mode)
        await self.store.mutate(approval=record)
        await self._transition(WorkflowState.APPROVED, "Operator approved evaluated plan", run_id, plan_id)
        if self.config.shadow_mode:
            await self._transition(WorkflowState.COMPLETED, "Shadow mode: no physical infrastructure controlled", run_id, plan_id)
        else:
            await self._transition(WorkflowState.APPLYING, "Applying plan inside simulation", run_id, plan_id)
            observed = await asyncio.wait_for(self.simulation.apply_plan(snapshot.incident, plan), self.config.simulation_timeout_sec)  # type: ignore[arg-type]
            await self._transition(WorkflowState.MONITORING, "Monitoring simulated outcome", run_id, plan_id)
            if observed:
                await self.store.mutate(mobility_state=observed)
                await self.publisher.mobility(observed, force=True)
            await self._transition(WorkflowState.COMPLETED, "Simulated application completed", run_id, plan_id)
        return record

    async def reject(self, run_id: str, note: str | None) -> ApprovalRecord:
        snapshot = await self.store.snapshot()
        if snapshot.run_id != run_id or snapshot.workflow_state != WorkflowState.AWAITING_APPROVAL or not snapshot.recommendation or not snapshot.recommendation.recommended_plan_id:
            raise ValueError("run is not awaiting approval")
        record = ApprovalRecord(run_id=run_id, recommended_plan_id=snapshot.recommendation.recommended_plan_id, decision=ApprovalDecision.REJECT, operator_note=note, shadow_mode=self.config.shadow_mode)
        await self.store.mutate(approval=record)
        await self._transition(WorkflowState.COMPLETED, "Recommendation rejected by operator", run_id)
        return record

    def _ensure_current(self, run_id: str, generation: int) -> None:
        if self.store.generation != generation:
            raise asyncio.CancelledError

    async def _transition(self, target: WorkflowState, message: str, run_id: str, plan_id: str | None = None, finalist_plan_ids: list[str] | None = None) -> None:
        snapshot = await self.store.snapshot()
        ensure_transition(snapshot.workflow_state, target)
        await self.store.mutate(workflow_state=target)
        await self._progress(target, message, run_id, plan_id, finalist_plan_ids)

    async def _progress(self, state: WorkflowState, message: str, run_id: str | None = None, plan_id: str | None = None, finalist_plan_ids: list[str] | None = None) -> None:
        snapshot = await self.store.snapshot()
        event = WorkflowEvent(run_id=run_id or snapshot.run_id, state=state, message=message, incident_id=snapshot.incident.incident_id if snapshot.incident else None, plan_id=plan_id, finalist_plan_ids=finalist_plan_ids or [])
        await self.hub.publish("WORKFLOW_STATUS", event)
        logger.info("workflow_event run_id=%s incident_id=%s plan_id=%s phase=%s message=%s", event.run_id, event.incident_id, plan_id, state.value, message)


def build_engine(config: Settings = settings) -> WorkflowEngine:
    simulation = MockSimulationAdapter() if config.simulation_mode == "mock" else LiveSimulationAdapter()
    intelligence = MockIntelligenceAdapter() if config.intelligence_mode == "mock" else LiveIntelligenceAdapter()
    return WorkflowEngine(state_store, event_hub, simulation, intelligence, config, event_publisher)


workflow_engine = build_engine()
