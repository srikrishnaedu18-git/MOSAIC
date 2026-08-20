"""Stable adapter boundary around Role 1 and Role 2 public APIs."""

from .intelligence import IntelligenceAdapter, LiveIntelligenceAdapter, MockIntelligenceAdapter
from .simulation import LiveSimulationAdapter, MockSimulationAdapter, SimulationAdapter

__all__ = ["IntelligenceAdapter", "LiveIntelligenceAdapter", "MockIntelligenceAdapter", "SimulationAdapter", "LiveSimulationAdapter", "MockSimulationAdapter"]
