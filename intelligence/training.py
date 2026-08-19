"""Train and persist an XGBoost surrogate from SUMO-labelled JSONL records."""

import json
from pathlib import Path

FEATURES = ("vehicle_count", "queue_vehicles", "mean_occupancy", "capacity_reduction",
            "duration_sec", "intervention_level", "signal_changes", "reroute_ratio",
            "transit_priorities", "seed")
TARGETS = ("total_person_delay_sec", "avg_travel_time_sec", "avg_bus_delay_sec",
           "max_queue_vehicles", "max_link_utilization")


def train_xgboost(dataset: Path, model_dir: Path) -> dict[str, float]:
    try:
        import joblib
        import numpy as np
        from xgboost import XGBRegressor
    except ImportError as exc:
        raise RuntimeError("Install intelligence/requirements.txt before training") from exc
    records = [json.loads(line) for line in dataset.read_text(encoding="utf-8").splitlines() if line]
    if len(records) < 30:
        raise ValueError("at least 30 labelled records are required")
    future_values = {"EXPECTED": 0, "STRESS": 1, "LOW_COMPLIANCE": 2}
    x = np.array([[float(record["features"][name]) for name in FEATURES] +
                  [future_values[record["features"]["future"]]] for record in records])
    split = max(1, int(len(x) * .8)); model_dir.mkdir(parents=True, exist_ok=True)
    metrics = {}
    for target in TARGETS:
        y = np.array([record["target"]["metrics"][target] for record in records])
        model = XGBRegressor(n_estimators=100, max_depth=4, learning_rate=.05,
                             random_state=42, n_jobs=1)
        model.fit(x[:split], y[:split]); predictions = model.predict(x[split:])
        metrics[f"{target}_mae"] = float(np.mean(np.abs(predictions - y[split:]))) if split < len(x) else 0.0
        joblib.dump(model, model_dir / f"{target}.joblib")
    (model_dir / "metadata.json").write_text(json.dumps({"features": FEATURES + ("future_type",),
        "future_encoding": future_values, "records": len(records), "metrics": metrics}, indent=2))
    return metrics
