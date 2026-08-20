"""Environment-backed backend configuration with hackathon-safe defaults."""

import os
from dataclasses import dataclass, field


def _csv(name: str, default: str) -> tuple[str, ...]:
    return tuple(value.strip() for value in os.getenv(name, default).split(",") if value.strip())


@dataclass(frozen=True)
class Settings:
    host: str = field(default_factory=lambda: os.getenv("MOSAIC_HOST", "127.0.0.1"))
    port: int = field(default_factory=lambda: int(os.getenv("MOSAIC_PORT", "8000")))
    mode: str = field(default_factory=lambda: os.getenv("MOSAIC_MODE", "mock").lower())
    simulation_mode: str = field(default_factory=lambda: os.getenv("MOSAIC_SIMULATION_MODE", os.getenv("MOSAIC_MODE", "mock")).lower())
    intelligence_mode: str = field(default_factory=lambda: os.getenv("MOSAIC_INTELLIGENCE_MODE", os.getenv("MOSAIC_MODE", "mock")).lower())
    simulation_timeout_sec: float = field(default_factory=lambda: float(os.getenv("MOSAIC_SIMULATION_TIMEOUT_SEC", "300")))
    intelligence_timeout_sec: float = field(default_factory=lambda: float(os.getenv("MOSAIC_AI_TIMEOUT_SEC", "30")))
    mobility_broadcast_interval_sec: float = field(default_factory=lambda: float(os.getenv("MOSAIC_UI_UPDATE_INTERVAL_SEC", "0.5")))
    websocket_heartbeat_sec: float = field(default_factory=lambda: float(os.getenv("MOSAIC_WS_HEARTBEAT_SEC", "20")))
    log_level: str = field(default_factory=lambda: os.getenv("MOSAIC_LOG_LEVEL", "INFO"))
    shadow_mode: bool = field(default_factory=lambda: os.getenv("MOSAIC_SHADOW_MODE", "true").lower() in {"1", "true", "yes"})
    cors_origins: tuple[str, ...] = field(default_factory=lambda: _csv(
        "MOSAIC_CORS_ORIGINS",
        "http://127.0.0.1:4173,http://localhost:4173,http://127.0.0.1:5173,http://localhost:5173",
    ))

    def __post_init__(self) -> None:
        if any(value not in {"mock", "live"} for value in (self.mode, self.simulation_mode, self.intelligence_mode)):
            raise ValueError("MOSAIC mode values must be mock or live")


settings = Settings()
