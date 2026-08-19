import argparse
import json
import time
from pathlib import Path

import psutil

from contracts import CandidatePlan, FutureType, Incident, IncidentType
from .config import SimulationConfig
from .runner import get_mobility_state, run_counterfactual_batch, run_counterfactual_detailed

ROOT = Path(__file__).parents[3]


def _examples():
    examples = ROOT / "contracts" / "examples"
    return (Incident.model_validate_json((examples / "incident.json").read_text()),
            CandidatePlan.model_validate_json((examples / "candidate_plan.json").read_text()))


def main() -> None:
    parser = argparse.ArgumentParser(prog="mosaic-sim")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    baseline = sub.add_parser("run-baseline"); baseline.add_argument("--gui", action="store_true")
    example = sub.add_parser("run-example"); example.add_argument("--scenario", choices=("railway", "accident"), default="railway")
    benchmark = sub.add_parser("benchmark"); benchmark.add_argument("--plans", type=int, choices=(1, 2, 3), default=3)
    args = parser.parse_args()
    if args.command == "doctor":
        import traci, sumolib
        print(json.dumps({"sumocfg": str(SimulationConfig().sumocfg), "traci": traci.__file__,
                          "sumolib": sumolib.__file__}, indent=2)); return
    incident, plan = _examples()
    if args.command == "run-baseline":
        if args.gui:
            print(get_mobility_state(at_sec=120, gui=True).model_dump_json(indent=2)); return
        baseline_incident = incident.model_copy(update={"type": IncidentType.ACCIDENT,
            "parameters": incident.parameters.model_copy(update={"capacity_reduction_ratio": 0,
                "gate_closure_eta_sec": None, "gate_reopen_eta_sec": None, "lanes_blocked": 0})})
        baseline_plan = plan.model_copy(update={"plan_id": "BASELINE_L0", "intervention_level": 0,
            "signal_actions": [], "route_guidance": [], "transit_priority": []})
        run = run_counterfactual_detailed(baseline_incident, baseline_plan, FutureType.EXPECTED)
        print(json.dumps({"result": run.result.model_dump(mode="json"),
                          "snapshot_times": sorted(run.snapshots)}, indent=2)); return
    if args.command == "run-example":
        if args.scenario == "accident":
            incident = incident.model_copy(update={"type": IncidentType.ACCIDENT,
                "parameters": incident.parameters.model_copy(update={"gate_closure_eta_sec": None,
                    "gate_reopen_eta_sec": None, "lanes_blocked": 1})})
        run = run_counterfactual_detailed(incident, plan, FutureType.EXPECTED)
        print(json.dumps({"result": run.result.model_dump(mode="json"), "events": run.events,
                          "diagnostics": run.diagnostics, "snapshot_times": sorted(run.snapshots)}, indent=2)); return
    process = psutil.Process(); before = process.memory_info().rss; started = time.perf_counter()
    plans = [plan.model_copy(update={"plan_id": f"BENCHMARK_{index}"}) for index in range(args.plans)]
    completed = run_counterfactual_batch(incident, plans)
    print(json.dumps({"runs": len(completed), "elapsed_sec": round(time.perf_counter()-started, 3),
        "rss_delta_mb": round((process.memory_info().rss-before)/1024**2, 3),
        "success": all(result.valid for result in completed)}, indent=2))


if __name__ == "__main__": main()
