"""MOSAIC FastAPI application factory."""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from contracts import CONTRACT_VERSION

from .api.routes import router
from .websocket.hub import event_hub


def create_app() -> FastAPI:
    app = FastAPI(
        title="MOSAIC Integration API",
        version=CONTRACT_VERSION,
        description="Contract validation and integration skeleton for MOSAIC v4.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:4173", "http://localhost:4173", "http://127.0.0.1:5173", "http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    @app.websocket("/ws")
    async def websocket_events(websocket: WebSocket) -> None:
        await event_hub.connect(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            await event_hub.disconnect(websocket)

    return app


app = create_app()
