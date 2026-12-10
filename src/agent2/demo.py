"""Reproducible synthetic integration demonstration; never market evidence."""
from pathlib import Path
import numpy as np
import pandas as pd
import exchange_calendars as xcals
from .data import digest, close_time
from .records import write_json, run_experiment, reproduce


def demo(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    inputs = root / "synthetic_inputs"
    inputs.mkdir()
    dates = xcals.get_calendar("XNYS", start="2017-01-01", end="2019-01-01").sessions
    rng = np.random.default_rng(42)
    frame = pd.DataFrame({"date": [str(d.date()) for d in dates],
                          "value": 100 * np.exp(np.cumsum(rng.normal(.0002, .008, len(dates))))})
    frame["dataset_id"], frame["unit"], frame["source"] = "synthetic_sp500_shape", "index_points", "synthetic"
    frame["available_at"] = [str(close_time(d, {"calendar": "XNYS"})) for d in dates]
    csv, manifest = inputs / "synthetic_price.csv", inputs / "synthetic_manifest.json"
    frame.to_csv(csv, index=False)
    write_json(manifest, {"dataset_id": "synthetic_sp500_shape", "spec": {"unit": "index_points"},
                         "observation_start": frame.date.min(), "observation_end": frame.date.max(),
                         "csv_sha256": digest(csv), "source": {"provider": "synthetic", "seed": 42}})
    config = {"id": "SYNTHETIC-001", "author": "Jimmy", "contributor": "jimmy", "status": "experimental",
              "hypothesis": "Software demonstration of five-session momentum, not empirical S&P 500 evidence",
              "rationale": "Check end-to-end calculations, timing, benchmark comparison and immutable records",
              "alternatives": ["OLS and Ridge compared against no-change; complex models documented only"],
              "limitations": ["Synthetic prices; no financial finding", "Fixed alpha; no hyperparameter search",
                              "No significance test or confidence interval", "Only two training-window policies compared"],
              "methods": ["M001", "M002", "M003", "V001", "V002", "V003"], "seed": 42,
              "access": {"partition": "training", "authorised": True, "start": "2017-01-01", "end": "2019-01-01"},
              "timing": "strict", "datasets": {"price": {"csv": str(csv.resolve()), "manifest": str(manifest.resolve()),
                  "sha256": digest(csv), "manifest_sha256": digest(manifest), "dataset_id": "synthetic_sp500_shape",
                  "unit": "index_points", "calendar": "XNYS", "positive": True,
                  "availability_evidence": "Synthetic timestamps explicitly assigned at exchange close",
                  "vintage_evidence": "Immutable seeded synthetic construction"}},
              "price_dataset": "price", "market": {"name": "Synthetic XNYS demonstration", "calendar": "XNYS"},
              "origins": [str(t) for t in pd.date_range("2017-01-13T12:00:00Z", "2018-12-14T12:00:00Z", freq="W-FRI")],
              "horizon_days": 7, "factors": [{"kind": "momentum", "dataset": "price", "lookback": 5,
                  "formula": "P_last/P_5_sessions_before-1", "unit": "fraction", "lag_observations": 0,
                  "mechanism": "Hypothetical persistence of price movements", "expected_sign": "Uncertain",
                  "failure_reason": "Short-horizon reversal or noise", "max_staleness_days": 7}],
              "models": [{"name": "no_change"}, {"name": "ols"}, {"name": "ridge", "alpha": 1.0}],
              "training": {"kind": "expanding", "min_origins": 20}, "retrain_every": 1,
              "evaluation": {"start": "2017-08-01T00:00:00Z", "end": "2018-12-14T12:00:00Z"}}
    outcomes = []
    for i, policy in enumerate(({"kind": "expanding", "min_origins": 20},
                                {"kind": "rolling", "min_origins": 20, "window_origins": 26}), 1):
        config["id"], config["training"] = f"SYNTHETIC-{i:03d}", policy
        path = root / f"synthetic_config_{i:03d}.json"
        write_json(path, config, exclusive=True)
        folder = run_experiment(path, root / "runs")
        outcomes.append({"id": config["id"], "folder": str(folder), "reproduction": reproduce(folder)})
    return {"status": "synthetic_software_demonstration", "runs": outcomes,
            "specifications_examined": 6, "empirical_result": False}
