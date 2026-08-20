"""Role 3 object-movement and event-transport integration tests."""

import asyncio
import json
from pathlib import Path

import httpx

from backend.app.main import app
from backend.app.services.orchestration import MosaicOrchestrator, orchestrator
from backend.app.websocket.hub import EventHub
from contracts import FutureType, Incident, MobilityState, SimulationResult, WebSocketEventType

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def load(model, name):
    return model.model_validate_json((EXAMPLES / name).read_text())


def request(method: str, path: str, **kwargs) -> httpx.Response:
    async def send() -> httpx.Response:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(send())


def test_orchestrator_moves_contracts_into_intelligence_without_redefinition():
    service = MosaicOrchestrator()
    incident = load(Incident, "incident.json")
    mobility = load(MobilityState, "mobility_state.json")
    service.set_incident(incident); service.set_mobility(mobility)
    candidates, estimates, finalists = service.analyze()
    assert 6 <= len(candidates) <= 10
    assert len(estimates) == len(candidates)
    assert 1 <= len(finalists) <= 3
    assert all(item.schema_version == "1.0" for item in candidates + estimates)


def test_http_scenario_state_analysis_and_reset_flow():
    orchestrator.reset()
    incident = json.loads((EXAMPLES / "incident.json").read_text())
    mobility = json.loads((EXAMPLES / "mobility_state.json").read_text())
    assert request("POST", "/api/v1/incidents", json=incident).status_code == 200
    assert request("POST", "/api/v1/mobility-state", json=mobility).status_code == 200
    analysis = request("POST", "/api/v1/analysis")
    assert analysis.status_code == 200
    assert 1 <= len(analysis.json()["finalists"]) <= 3
    assert request("POST", "/api/v1/reset").json() == {"status": "reset"}


def test_analysis_requires_both_inputs():
    orchestrator.reset()
    response = request("POST", "/api/v1/analysis")
    assert response.status_code == 409


def test_simulation_results_complete_decision_flow():
    orchestrator.reset()
    incident = json.loads((EXAMPLES / "incident.json").read_text())
    mobility = json.loads((EXAMPLES / "mobility_state.json").read_text())
    base = load(SimulationResult, "simulation_result.json")
    request("POST", "/api/v1/incidents", json=incident)
    request("POST", "/api/v1/mobility-state", json=mobility)
    finalists = request("POST", "/api/v1/analysis").json()["finalists"]
    results = [
        base.model_copy(update={
            "simulation_id": f"SIM_{plan['plan_id']}_{future.value}",
            "plan_id": plan["plan_id"],
            "future_type": future,
        }).model_dump(mode="json")
        for plan in finalists for future in FutureType
    ]
    response = request("POST", "/api/v1/simulation-results", json=results)
    assert response.status_code == 200
    assert response.json()["status"] == "SAFE_TO_ACT"
    assert response.json()["recommended_plan_id"]


def test_event_hub_uses_frozen_envelope():
    class FakeSocket:
        messages = []
        async def accept(self): pass
        async def send_json(self, value): self.messages.append(value)
    async def run():
        hub = EventHub(); socket = FakeSocket(); await hub.connect(socket)  # type: ignore[arg-type]
        await hub.publish(WebSocketEventType.INCIDENT, load(Incident, "incident.json"))
        return socket.messages[0]
    message = asyncio.run(run())
    assert message["event_type"] == "INCIDENT"
    assert message["payload"]["schema_version"] == "1.0"
