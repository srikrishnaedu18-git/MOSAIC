"""Role 3 workflow, adapters, state, approval, and transport acceptance tests."""

import asyncio
import json
from pathlib import Path

import httpx
import pytest

from backend.app.adapters import LiveIntelligenceAdapter, MockIntelligenceAdapter, MockSimulationAdapter
from backend.app.config import Settings
from backend.app.internal.models import WorkflowState
from backend.app.main import app
from backend.app.orchestration.engine import WorkflowEngine, workflow_engine
from backend.app.services.state_store import StateStore, state_store
from backend.app.websocket.hub import EventHub
from backend.app.websocket.publisher import EventPublisher
from contracts import Incident, IncidentType, MobilityState, WebSocketEventType

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def load(model, name): return model.model_validate_json((EXAMPLES / name).read_text())
def incident(): return load(Incident, "incident.json")


def request(method: str, path: str, **kwargs) -> httpx.Response:
    async def send():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(send())


def isolated_engine(simulation=None, intelligence=None, timeout=2) -> tuple[WorkflowEngine, StateStore]:
    store = StateStore()
    config = Settings(mode="mock", simulation_timeout_sec=timeout, intelligence_timeout_sec=timeout)
    return WorkflowEngine(store, EventHub(), simulation or MockSimulationAdapter(), intelligence or MockIntelligenceAdapter(), config), store


def test_state_starts_empty_and_reset_clears_everything():
    engine, store = isolated_engine()
    async def run():
        assert (await store.snapshot()).recommendation is None
        await engine.create_incident(incident()); await engine.start(); await engine.wait()
        assert (await store.snapshot()).simulation_results
        await engine.cancel_and_reset(); return await store.snapshot()
    snapshot = asyncio.run(run())
    assert snapshot.workflow_state == WorkflowState.IDLE
    assert snapshot.incident is snapshot.recommendation is snapshot.approval is None
    assert snapshot.candidates == snapshot.simulation_results == []


def test_complete_mock_railway_flow_and_human_approval():
    engine, store = isolated_engine()
    async def run():
        await engine.create_incident(incident()); run_id = await engine.start(); await engine.wait()
        before = await store.snapshot()
        record = await engine.approve(run_id, before.recommendation.recommended_plan_id, "Approved in test")
        return before, record, await store.snapshot()
    before, record, after = asyncio.run(run())
    assert len(before.candidates) == len(before.estimates) == 6
    assert len(before.finalists) == 3 and len(before.simulation_results) == 9
    assert before.recommendation.status.value == "SAFE_TO_ACT"
    assert before.workflow_state == WorkflowState.AWAITING_APPROVAL
    assert record.shadow_mode and after.workflow_state == WorkflowState.COMPLETED
    assert set(before.timings_sec) == {"mobility_state", "ai_pre_analysis", "simulation_batch", "ai_final_decision", "total_workflow"}
    assert before.analysis_context and before.analysis_context.forecasts


def test_complete_mock_accident_flow():
    engine, store = isolated_engine()
    accident = incident().model_copy(update={"incident_id":"INC_ACC_001","scenario_id":"ACCIDENT_001","type":IncidentType.ACCIDENT,"parameters":incident().parameters.model_copy(update={"capacity_reduction_ratio":.6,"expected_duration_sec":1800,"duration_uncertainty_sec":600,"lanes_blocked":2,"gate_closure_eta_sec":None,"gate_reopen_eta_sec":None})})
    async def run():
        await engine.create_incident(accident); await engine.start(); await engine.wait(); return await store.snapshot()
    snapshot=asyncio.run(run())
    assert snapshot.incident.type.value=="ACCIDENT" and len(snapshot.simulation_results)==9
    assert snapshot.recommendation.status.value=="SAFE_TO_ACT"


def test_duplicate_start_is_idempotent_and_untested_plan_cannot_be_approved():
    engine, store = isolated_engine()
    async def run():
        await engine.create_incident(incident()); first = await engine.start(); second = await engine.start(); await engine.wait()
        with pytest.raises(ValueError, match="recommended plan"):
            await engine.approve(first, "ARBITRARY_PLAN", None)
        return first, second, await store.snapshot()
    first, second, snapshot = asyncio.run(run())
    assert first == second and snapshot.workflow_state == WorkflowState.AWAITING_APPROVAL


def test_operator_rejection_keeps_ai_recommendation_unchanged():
    engine, store = isolated_engine()
    async def run():
        await engine.create_incident(incident()); run_id=await engine.start(); await engine.wait()
        original=(await store.snapshot()).recommendation
        await engine.reject(run_id, "Not today")
        return original, await store.snapshot()
    original, snapshot=asyncio.run(run())
    assert original.status.value == "SAFE_TO_ACT"
    assert snapshot.recommendation == original and snapshot.approval.decision.value == "REJECT"


def test_simulation_timeout_fails_safely_and_backend_state_survives():
    class SlowSimulation(MockSimulationAdapter):
        async def get_mobility_state(self, incident): await asyncio.sleep(.05); return await super().get_mobility_state(incident)
    engine, store = isolated_engine(simulation=SlowSimulation(), timeout=.001)
    async def run():
        await engine.create_incident(incident()); await engine.start(); await engine.wait(); return await store.snapshot()
    snapshot=asyncio.run(run())
    assert snapshot.workflow_state == WorkflowState.FAILED
    assert snapshot.recommendation is None and "TimeoutError" in snapshot.error


def test_intelligence_failure_and_reset_during_run_do_not_leak_stale_results():
    class BrokenIntelligence(MockIntelligenceAdapter):
        async def generate_and_screen_plans(self,state,incident): raise RuntimeError("role2 unavailable")
    broken, broken_store=isolated_engine(intelligence=BrokenIntelligence())
    class SlowSimulation(MockSimulationAdapter):
        async def get_mobility_state(self,incident): await asyncio.sleep(.05); return await super().get_mobility_state(incident)
    slow, slow_store=isolated_engine(simulation=SlowSimulation())
    async def run():
        await broken.create_incident(incident());await broken.start();await broken.wait();failed=await broken_store.snapshot()
        await slow.create_incident(incident());await slow.start();await slow.cancel_and_reset();reset=await slow_store.snapshot()
        return failed,reset
    failed,reset=asyncio.run(run())
    assert failed.workflow_state==WorkflowState.FAILED and "role2 unavailable" in failed.error
    assert reset.workflow_state==WorkflowState.IDLE and reset.simulation_results==[]


def test_live_role2_adapter_returns_canonical_outputs():
    async def run():
        adapter=LiveIntelligenceAdapter(); state=load(MobilityState,"mobility_state.json"); inc=incident()
        output=await adapter.generate_and_screen_plans(state,inc)
        return output
    output=asyncio.run(run())
    assert 6 <= len(output.candidates) <= 10 and 1 <= len(output.finalists) <= 3
    assert all(item.schema_version == "1.0" for item in output.candidates + output.estimates)
    assert output.context.forecasts and output.context.impact_edge_ids


def test_http_state_scenario_start_status_recommendation_and_reset():
    async def run():
        await workflow_engine.cancel_and_reset()
        payload=json.loads((EXAMPLES/"incident.json").read_text())
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test") as client:
            assert (await client.post("/api/v1/scenarios/incident",json=payload)).status_code==200
            started=await client.post("/api/v1/analysis/start")
            assert started.status_code==202 and started.json()["run_id"]
            await workflow_engine.wait()
            state=(await client.get("/api/v1/state")).json()
            assert state["workflow_state"]=="AWAITING_APPROVAL" and state["recommendation"]
            approval=await client.post("/api/v1/control/approve",json={"run_id":state["run_id"],"plan_id":state["recommendation"]["recommended_plan_id"]})
            assert approval.status_code==200
            assert (await client.post("/api/v1/scenarios/reset")).json()=={"status":"reset"}
            assert (await client.get("/api/v1/state")).json()["workflow_state"]=="IDLE"
    asyncio.run(run())


def test_invalid_incident_rejected_and_analysis_without_incident_conflicts():
    asyncio.run(workflow_engine.cancel_and_reset())
    payload=json.loads((EXAMPLES/"incident.json").read_text()); payload["severity"]="IMPOSSIBLE"
    assert request("POST","/api/v1/scenarios/incident",json=payload).status_code==422
    assert request("POST","/api/v1/analysis/start").status_code==409


def test_event_hub_multiple_clients_disconnect_and_frozen_envelope():
    class FakeSocket:
        def __init__(self): self.messages=[]
        async def accept(self): pass
        async def send_json(self,value): self.messages.append(value)
    async def run():
        hub=EventHub(); one,two=FakeSocket(),FakeSocket(); await hub.connect(one);await hub.connect(two)
        await hub.publish(WebSocketEventType.INCIDENT,incident());await hub.disconnect(one);await hub.publish("WORKFLOW_STATUS",{"state":"IDLE"})
        return one,two,hub
    one,two,hub=asyncio.run(run())
    assert len(one.messages)==1 and len(two.messages)==2 and hub.connection_count==1
    assert two.messages[0]["payload"]["schema_version"]=="1.0"


def test_failed_socket_is_isolated_and_high_frequency_mobility_is_throttled():
    class Good:
        def __init__(self):self.messages=[]
        async def accept(self):pass
        async def send_json(self,value):self.messages.append(value)
    class Bad(Good):
        async def send_json(self,value):raise RuntimeError("gone")
    async def run():
        hub=EventHub();good,bad=Good(),Bad();await hub.connect(good);await hub.connect(bad)
        publisher=EventPublisher(hub,mobility_interval_sec=60);state=load(MobilityState,"mobility_state.json")
        first=await publisher.mobility(state);second=await publisher.mobility(state)
        return first,second,good,hub
    first,second,good,hub=asyncio.run(run())
    assert first and not second and len(good.messages)==1 and hub.connection_count==1
