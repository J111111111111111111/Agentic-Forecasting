"""Jimmy's bounded EXP-001 rerun on the authorised first-60% partition only.

Fixed choices, made before inspecting errors: Friday noon UTC, next-Friday close,
five-session momentum, no-change/OLS/Ridge(alpha=1), 2015-onward walk-forward errors,
expanding and 156-origin rolling windows. Never reads validation/test data.
"""
import argparse
import copy
import json
from pathlib import Path
import pandas as pd
from src.agent2.records import write_json, run_experiment, reproduce, compare


def run(split_root, config_root, output_root):
    split_root = Path(split_root).resolve()
    split = json.loads((split_root / "split_manifest.json").read_text())
    training = split["partitions"]["training"]
    if split["contributor"] != "jimmy" or training["authorised_for_modelling"] is not True:
        raise ValueError("Jimmy's explicit training authorisation required")
    config_root = Path(config_root).resolve()
    config_root.mkdir(parents=True, exist_ok=False)
    cfg = {"id": "EXP-001-training-expanding-r01", "author": "Jimmy", "contributor": "jimmy",
        "status": "experimental", "seed": 0,
        "hypothesis": "Does five-session S&P 500 momentum improve next-Friday closing-level forecasts over no-change?",
        "rationale": "Short-run persistence is a hypothesis; compare an interpretable return model with unchanged price",
        "alternatives": ["No-change benchmark, OLS and Ridge(alpha=1), fixed before errors",
                         "Expanding default and 156-origin rolling sensitivity, not selected by best result",
                         "Rates/VIX and complex models deferred to separate experiments"],
        "limitations": ["Only the first 60% training partition is used; walk-forward errors are internal training research",
                        "Historical publication timestamps and revisions are unverified",
                        "Assume availability one hour after exchange close; this is not verified point-in-time evidence",
                        "No external validation/test evaluation, hyperparameter search or formal significance test",
                        "Weekly labels span about six closing sessions from the last Thursday close; errors may overlap"],
        "methods": ["M001", "M002", "M003", "V001", "V002", "V003"],
        "access": {"partition": "training", "authorised": True, "start": training["start"], "end": training["end"]},
        "timing": "exploratory", "datasets": {"price": {
            "csv": str(split_root / training["csv"]),
            "manifest": str(split_root / "training" / "manifest.json"),
            "sha256": training["csv_sha256"], "manifest_sha256": training["manifest_sha256"],
            "dataset_id": "sp500_price", "unit": "index_points", "calendar": "XNYS", "positive": True,
            "assumed_delay_hours": 1,
            "availability_assumption": "Assume each complete daily close available one hour after XNYS session close; current-history revisions remain unverified",
            "availability_evidence": None, "vintage_evidence": None}},
        "price_dataset": "price", "market": {"name": "S&P 500 candidate", "calendar": "XNYS"},
        "origins": [str(t) for t in pd.date_range("2010-01-15T12:00:00Z", training["end"] + "T12:00:00Z", freq="W-FRI")],
        "horizon_days": 7, "max_price_staleness_days": 7,
        "factors": [{"kind": "momentum", "dataset": "price", "lookback": 5,
            "formula": "P_last_available/P_5_sessions_before-1", "unit": "fraction", "lag_observations": 0,
            "mechanism": "Hypothesised short-run price persistence", "expected_sign": "Uncertain; estimate rather than impose",
            "failure_reason": "Reversal, noise, market efficiency or parameter instability", "max_staleness_days": 7}],
        "models": [{"name": "no_change"}, {"name": "ols"}, {"name": "ridge", "alpha": 1.0}],
        "training": {"kind": "expanding", "min_origins": 52}, "retrain_every": 1,
        "evaluation": {"start": "2015-01-02T12:00:00Z", "end": training["end"] + "T23:59:59Z"}}
    paths, outcomes = [], []
    for name, policy in (("expanding", {"kind": "expanding", "min_origins": 52}),
                         ("rolling", {"kind": "rolling", "min_origins": 52, "window_origins": 156})):
        variant = copy.deepcopy(cfg)
        variant["id"], variant["training"] = f"EXP-001-training-{name}-r01", policy
        config = config_root / f"jimmy_sp500_momentum_training_{name}_r01.json"
        write_json(config, variant, exclusive=True)
        folder = run_experiment(config, output_root)
        paths.append(folder)
        outcomes.append({"id": variant["id"], "folder": str(folder), "reproduction": reproduce(folder)})
    comparison = compare(paths)
    # Only training-derived metrics and counts are emitted; no holdout data are opened.
    summary = {"author": "Jimmy", "status": "exploratory_training_only", "runs": outcomes,
               "comparison": comparison, "external_validation_test_evaluated": False}
    write_json(config_root / "training_results.json", summary, exclusive=True)
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split-root", required=True)
    p.add_argument("--config-root", required=True)
    p.add_argument("--output-root", required=True)
    a = p.parse_args()
    result = run(a.split_root, a.config_root, a.output_root)
    print(json.dumps({"status": result["status"], "runs": result["runs"]}, indent=2))
