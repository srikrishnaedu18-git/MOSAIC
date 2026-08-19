"""MOSAIC FastAPI application factory."""

from fastapi import FastAPI

from contracts import CONTRACT_VERSION

from .api.routes import router


def create_app() -> FastAPI:
    app = FastAPI(
        title="MOSAIC Integration API",
        version=CONTRACT_VERSION,
        description="Contract validation and integration skeleton for MOSAIC v4.",
    )
    app.include_router(router)
    return app


app = create_app()
