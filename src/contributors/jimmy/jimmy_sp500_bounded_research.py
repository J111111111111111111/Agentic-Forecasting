"""Jimmy's bounded training-only search; reuses Agent 2 without changing its evaluator.

No provider access, adaptive search, model promotion or protected-partition scoring.
"""
import argparse
import copy
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import sys

import pandas as pd

from src.agent2 import backtesting, data, factors, library, metrics, models, records


def environment():
    return {"python": platform.python_version(), **{
        name: importlib.metadata.version(name)
        for name in ("numpy", "pandas", "exchange-calendars")}}


def evaluator_hashes():
    modules = (backtesting, data, factors, library, metrics, models, records)
    return {Path(m.__file__).name: data.digest(m.__file__) for m in modules} | {
        "jimmy_sp500_bounded_research.py": data.digest(__file__)}


def validate_protocol(p):
    cfg = p["config"]
    records.validate_config(cfg)
    if cfg["contributor"] != "jimmy":
        raise ValueError("Use Jimmy's contributor scope")
    access = cfg["access"]
    if access.get("partition") != "training" or access.get("authorised") is not True:
        raise ValueError("Explicit training-only authorisation required")
    if p.get("metric") != "mape" or p.get("max_worst_ape_ratio") != 1.0:
        raise ValueError("Fixed MAPE ranking and no-worse worst-APE gate required")
    candidates = p["candidates"]
    budget = p["max_experiments"]
    if type(budget) is not int or not 1 <= len(candidates) <= budget <= 8:
        raise ValueError("Predeclared budget must cover 1–8 candidates")
    names = []
    for c in candidates:
        if set(c) != {"id", "rationale", "model", "training"} or not c["rationale"]:
            raise ValueError("Candidate requires ID, rationale, model and training policy only")
        records.safe_name(c["id"])
        names.append(c["id"])
        spec = c["model"]
        if set(spec) - {"name", "alpha"} or spec["name"] not in ("ols", "ridge"):
            raise ValueError("Only existing OLS/Ridge candidate models allowed")
        alpha = spec.get("alpha", 1.0)
        if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not math.isfinite(alpha) or alpha < 0:
            raise ValueError("Finite nonnegative alpha required")
        policy = c["training"]
        if set(policy) - {"kind", "min_origins", "window_origins"}:
            raise ValueError("Unknown training-policy fields")
        minimum = policy["min_origins"]
        if type(minimum) is not int or minimum < len(cfg["factors"]) + 2:
            raise ValueError("Insufficient minimum training size")
        if policy["kind"] == "rolling":
            if type(policy.get("window_origins")) is not int or policy["window_origins"] < minimum:
                raise ValueError("Rolling window cannot be smaller than minimum training size")
        elif policy["kind"] != "expanding" or "window_origins" in policy:
            raise ValueError("Invalid training policy")
    if len(names) != len(set(names)):
        raise ValueError("Candidate IDs must be unique")
    folds = p["folds"]
    if not 2 <= len(folds) <= 8:
        raise ValueError("Predeclare 2–8 chronological training folds")
    previous_end = None
    for fold in folds:
        if set(fold) != {"start", "end"}:
            raise ValueError("Fold requires start and end only")
        start, end = data.utc(fold["start"]), data.utc(fold["end"])
        if (start > end or start.date() < pd.Timestamp(access["start"]).date()
                or end.date() > pd.Timestamp(access["end"]).date()
                or previous_end is not None and start <= previous_end):
            raise ValueError("Folds must be disjoint, chronological and inside training")
        previous_end = end
    origins = [data.utc(o) for o in cfg["origins"]]
    if origins != sorted(set(origins)):
        raise ValueError("Origins must be unique and chronological")
    if any(o.date() < pd.Timestamp(access["start"]).date() or
           (o + pd.Timedelta(days=cfg["horizon_days"])).date() > pd.Timestamp(access["end"]).date()
           for o in origins):
        raise ValueError("All origins and target dates must remain inside training")
    for spec in cfg["datasets"].values():
        # Refuse broad/protected snapshots before CSV reading, using Agent 2's loader.
        data.load_snapshot(spec, access, cfg["timing"])
    return p


def freeze(config_path, search_path, output):
    """Freeze before any results; exact digest must be supplied when running."""
    cfg = records.load_config(config_path)
    plan = json.loads(Path(search_path).read_text(encoding="utf-8"))
    if set(plan) != {"candidates", "folds", "max_experiments"}:
        raise ValueError("Search plan permits candidates, folds and budget only")
    p = {"config": cfg, **plan, "metric": "mape", "max_worst_ape_ratio": 1.0,
         "evaluator_hashes": evaluator_hashes(), "environment": environment(),
         "method_cards": library.require_methods(cfg["methods"]),
         "scope": "training-only exploratory search; no validation/test or final adoption"}
    validate_protocol(p)
    records.write_json(output, p, exclusive=True)
    return {"protocol_sha256": data.digest(output), "candidates": len(p["candidates"])}


def verify_runtime(p):
    if p["evaluator_hashes"] != evaluator_hashes() or p["environment"] != environment():
        raise ValueError("Evaluator or dependency environment changed; investigate before a new protocol")
    if p["method_cards"] != library.require_methods(p["config"]["methods"]):
        raise ValueError("Frozen method cards changed")


def run(protocol, expected_hash, output):
    if data.digest(protocol) != expected_hash:
        raise ValueError("Frozen protocol hash mismatch")
    p = json.loads(Path(protocol).read_text(encoding="utf-8"))
    verify_runtime(p)
    validate_protocol(p)
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    records.write_json(root / "protocol.json", p, exclusive=True)
    ledger, pooled = [], {}
    reference = None
    for candidate in p["candidates"]:
        folder = root / candidate["id"]
        folder.mkdir()
        event = {"candidate": candidate, "status": "running", "folds": []}
        records.write_json(folder / "started.json", event, exclusive=True)
        try:
            pieces = []
            for i, fold in enumerate(p["folds"]):
                verify_runtime(p)
                cfg = copy.deepcopy(p["config"])
                cfg.update(models=[{"name": "no_change"}, candidate["model"]],
                           training=candidate["training"], evaluation=fold, retrain_every=1)
                result, checks, cards = records.calculate(cfg)
                predictions = result.pop("predictions")
                predictions.to_csv(folder / f"fold-{i}-predictions.csv", index=False)
                records.write_json(folder / f"fold-{i}-audit.json", {"result": result, "inputs": checks,
                                   "method_cards": cards}, exclusive=True)
                if result["failed_origins"] or result["excluded_origins"]:
                    # All exclusions retained; scoring completeness checked below against declared origins.
                    event.setdefault("warnings", []).append(f"Fold {i}: inspect exclusions/failures")
                expected = {str(data.utc(o)) for o in cfg["origins"]
                            if data.utc(fold["start"]) <= data.utc(o) <= data.utc(fold["end"])}
                actual = set(predictions[predictions.model == "no_change"].origin)
                if not expected or actual != expected:
                    raise ValueError("Incomplete fold: every declared evaluation origin must succeed")
                event["folds"].append({"fold": fold, "metrics": result["metrics"]})
                pieces.append(predictions)
            frame = pd.concat(pieces, ignore_index=True)
            sample = frame[frame.model == "no_change"][["origin", "target_time", "base", "actual", "predicted"]].reset_index(drop=True)
            if reference is None:
                reference = sample
            elif not reference.equals(sample):
                raise ValueError("Candidate benchmark samples differ; comparisons refused")
            stats = metrics.summarise(frame)
            score = stats[candidate["model"]["name"]]
            bench = stats["no_change"]
            event.update(status="complete", metrics=stats,
                         tail_gate=score["worst_ape"] <= bench["worst_ape"])
            pooled[candidate["id"]] = (score["mape"], event["tail_gate"])
        except Exception as exc:
            event.update(status="failed", error_type=type(exc).__name__, error=str(exc))
        ledger.append(event)
        records.write_json(folder / "result.json", event, exclusive=True)
        with (root / "ledger.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, default=str, allow_nan=False) + "\n")
    complete = all(e["status"] == "complete" for e in ledger)
    ranking = sorted(pooled, key=lambda k: (pooled[k][0], k)) if complete else []
    summary = {"status": "complete" if complete else "incomplete",
               "training_mape_ranking": ranking, "tail_gate_passes": [k for k in ranking if pooled[k][1]],
               "attempted": len(ledger), "budget": p["max_experiments"],
               "decision": "No model adopted; training search scores are selection-biased, not validation evidence.",
               "next": "Review failures and freeze a candidate before any separately authorised validation.",
               "protocol_sha256": expected_hash}
    records.write_json(root / "summary.json", summary, exclusive=True)
    records.write_json(root / "checksums.json", {str(f.relative_to(root)): data.digest(f)
                       for f in sorted(root.rglob("*")) if f.is_file()}, exclusive=True)
    return summary


def verify(root):
    root = Path(root)
    expected = json.loads((root / "checksums.json").read_text(encoding="utf-8"))
    actual = {str(f.relative_to(root)): data.digest(f) for f in root.rglob("*")
              if f.is_file() and f != root / "checksums.json"}
    if actual != expected:
        raise ValueError("Run bundle integrity mismatch")
    return {"verified": True, "files": len(actual),
            "warning": "Checksums detect changes; they are not signatures or write protection."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("--config", required=True)
    f.add_argument("--search", required=True)
    f.add_argument("--output", required=True)
    r = sub.add_parser("run")
    r.add_argument("--protocol", required=True)
    r.add_argument("--sha256", required=True)
    r.add_argument("--output", required=True)
    v = sub.add_parser("verify")
    v.add_argument("path")
    a = parser.parse_args(argv)
    try:
        if a.command == "freeze":
            result = freeze(a.config, a.search, a.output)
        elif a.command == "verify":
            result = verify(a.path)
        else:
            result = run(a.protocol, a.sha256, a.output)
        print(json.dumps(result, indent=2))
        return 0 if result.get("status", "complete") == "complete" else 1
    except (ValueError, KeyError, OSError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
