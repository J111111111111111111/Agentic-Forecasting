"""Artificial fixture; no real model, group approval, market data or forecast."""
from pathlib import Path
import pandas as pd
from src.agent2.data import close_time, digest
from .operator import spec_hash, write_json, run, reproduce


def make_fixture(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    days = ["2019-04-25", "2019-04-26", "2019-04-29", "2019-04-30", "2019-05-01", "2019-05-02"]
    frame = pd.DataFrame({"date": days, "value": [100, 103, 102, 106, 108, 110],
                          "dataset_id": "synthetic_index", "unit": "index_points", "source": "synthetic",
                          "available_at": [str(close_time(d, {"calendar": "XNYS"}) + pd.Timedelta(minutes=30)) for d in days],
                          "availability_status": "verified"})
    frame.to_csv(root / "price.csv", index=False)
    write_json(root / "manifest.json", {"dataset_id": "synthetic_index",
        "spec": {"provider": "synthetic", "identifier": "SYNTHETIC_INDEX", "unit": "index_points"},
        "observation_start": days[0], "observation_end": days[-1],
        "retrieved_at": "2019-05-03T11:00:00Z", "csv_sha256": digest(root / "price.csv")})
    spec = {"model_id": "SYNTHETIC-FROZEN-001", "version": 1, "author": "Jimmy",
        "usage": "synthetic_demo", "refit_policy": "frozen_only",
        "source_experiment_reference": "Artificial known-outcome software fixture; not an empirical experiment",
        "trained_through": "2019-04-24T22:00:00Z", "frozen_at": "2019-05-02T23:00:00Z",
        "market": {"name": "Synthetic XNYS fixture", "calendar": "XNYS", "target_definition": "synthetic_index_close"},
        "price_dataset": "price", "horizon_calendar_days": 7,
        "origin_rule": {"weekday": 4, "time_utc": "12:00:00"},
        "datasets": {"price": {"dataset_id": "synthetic_index", "provider": "synthetic", "identifier": "SYNTHETIC_INDEX",
                                "unit": "index_points", "calendar": "XNYS", "positive": True, "max_staleness_days": 4}},
        "factors": [{"name": "momentum5", "kind": "momentum", "dataset": "price", "lookback": 5,
                     "lag_observations": 0, "max_staleness_days": 4, "formula": "P_last/P_(last-5 sessions)-1",
                     "unit": "fraction", "rationale": "Artificial input for a known arithmetic outcome"}],
        "state": {"model": "ols", "alpha": 0, "mean": [0], "scale": [1], "coefficients": [.2], "intercept": .01, "rank": 1}}
    approval = {"status": "synthetic_fixture", "scope": "software_demo_only", "spec_sha256": spec_hash(spec),
                "approved_at": "2019-05-03T10:00:00Z", "note": "Artificial fixture, not a human or group decision"}
    request = {"run_id": "SYNTHETIC-AGENT3-001", "mode": "synthetic_demo", "purpose": "software_test",
               "spec": "model.json", "approval": "approval.json", "data_access_authorised": True,
               "cutoff": "2019-05-03T12:00:00Z", "target": "2019-05-10T20:00:00Z",
               "inputs": {"price": {"csv": "price.csv", "manifest": "manifest.json",
                   "csv_sha256": digest(root / "price.csv"), "manifest_sha256": digest(root / "manifest.json"),
                   "availability_evidence": "Explicitly constructed synthetic publication clock",
                   "revision_evidence": "Artificial immutable fixture, not historical observations"}}}
    write_json(root / "model.json", spec)
    write_json(root / "approval.json", approval)
    write_json(root / "request.json", request)
    return root / "request.json"


def demonstrate(root):
    root = Path(root)
    request = make_fixture(root / "fixture")
    folder = run(request, root / "runs")
    result = reproduce(folder)
    return {"software_demo_only": True, "experiment_folder": str(folder), **result}
