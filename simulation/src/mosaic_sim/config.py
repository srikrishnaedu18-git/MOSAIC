from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SimulationConfig:
    root: Path = Path(__file__).parents[2] / "networks" / "demo"
    seed: int = 42
    duration_sec: int = 1200
    queue_speed_mps: float = 0.1
    spillback_occupancy: float = 0.85
    car_occupancy: int = 1
    bus_occupancy: int = 35
    stress_demand_scale: float = 1.2
    stress_duration_scale: float = 1.35
    low_compliance_scale: float = 0.35

    @property
    def sumocfg(self) -> Path:
        return self.root / "baseline.sumocfg"


class SimulationError(RuntimeError): pass
class SumoUnavailableError(SimulationError): pass
class NetworkMissingError(SimulationError): pass
class PlanValidationError(SimulationError): pass
