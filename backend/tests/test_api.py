"""Integration checks for the minimal FastAPI surface."""

import json
import asyncio
from pathlib import Path

import httpx

from backend.app.main import app
from contracts import CONTRACT_VERSION

EXAMPLES = Path(__file__).parents[2] / "contracts" / "examples"


def example(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def request(method: str, path: str, **kwargs) -> httpx.Response:
    async def send() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_health() -> None:
    response = request("GET", "/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_contract_version() -> None:
    response = request("GET", "/api/v1/contracts/version")
    assert response.status_code == 200
    assert response.json() == {
        "contract_version": CONTRACT_VERSION,
        "schema_version": "1.0",
    }


def test_incident_validation_endpoint() -> None:
    payload = example("incident.json")
    assert request("POST", "/api/v1/contracts/validate/incident", json=payload).json() == payload


def test_candidate_plan_validation_rejects_bad_ratio() -> None:
    payload = example("candidate_plan.json")
    payload["route_guidance"][0]["target_diversion_ratio"] = 1.5
    response = request("POST", "/api/v1/contracts/validate/candidate-plan", json=payload)
    assert response.status_code == 422


def test_openapi_generation() -> None:
    schema = app.openapi()
    assert schema["info"]["version"] == CONTRACT_VERSION
    assert "/api/v1/health" in schema["paths"]
