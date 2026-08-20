"""MOSAIC FastAPI application factory."""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from contracts import CONTRACT_VERSION, WebSocketEventType

from .api.routes import router
from .config import settings
from .internal.models import WorkflowEvent
from .services.state_store import state_store
from .websocket.hub import event_hub


def create_app() -> FastAPI:
    app = FastAPI(
        title="MOSAIC Integration API",
        version=CONTRACT_VERSION,
        description="Contract validation and integration skeleton for MOSAIC v4.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    @app.websocket("/ws")
    async def websocket_events(websocket: WebSocket) -> None:
        await event_hub.connect(websocket)
        snapshot = await state_store.snapshot()
        if snapshot.mobility_state: await event_hub.send_to(websocket, WebSocketEventType.MOBILITY_STATE, snapshot.mobility_state)
        if snapshot.incident: await event_hub.send_to(websocket, WebSocketEventType.INCIDENT, snapshot.incident)
        for item in snapshot.candidates: await event_hub.send_to(websocket, WebSocketEventType.CANDIDATE_PLAN, item)
        for item in snapshot.estimates: await event_hub.send_to(websocket, WebSocketEventType.PLAN_ESTIMATE, item)
        if snapshot.analysis_context: await event_hub.send_to(websocket, "ANALYSIS_CONTEXT", snapshot.analysis_context)
        for item in snapshot.simulation_results: await event_hub.send_to(websocket, WebSocketEventType.SIMULATION_RESULT, item)
        if snapshot.recommendation: await event_hub.send_to(websocket, WebSocketEventType.RECOMMENDATION, snapshot.recommendation)
        await event_hub.send_to(websocket, "WORKFLOW_STATUS", WorkflowEvent(
            run_id=snapshot.run_id, state=snapshot.workflow_state, message="Current state replay",
            incident_id=snapshot.incident.incident_id if snapshot.incident else None,
        ))
        try:
            while True:
                message = await websocket.receive_text()
                if message == "ping":
                    await websocket.send_text("pong")
        except WebSocketDisconnect:
            await event_hub.disconnect(websocket)

    return app


app = create_app()
