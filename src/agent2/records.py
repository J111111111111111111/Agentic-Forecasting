"""Immutable run bundles; integrity verification, portable reproduction and comparison."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from .data import digest, load_snapshot
from .backtesting import backtest
from .library import require_methods, DEFAULT_LIBRARY, text_digest


def safe_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}", value):
        raise ValueError("Unsafe identifier")
    return value


def write_json(path, value, exclusive=False):
    with Path(path).open("x" if exclusive else "w", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, indent=2, allow_nan=False, default=str)
        out.write("\n")


def validate_config(cfg):
    safe_name(cfg["id"])
    safe_name(cfg["contributor"])
    if cfg["contributor"] != cfg["contributor"].lower():
        raise ValueError("Contributor identifier must be lowercase")
    for key in ("author", "hypothesis", "rationale", "alternatives", "limitations", "methods"):
        if not cfg.get(key):
            raise ValueError(f"Inspectable decision record requires {key}")
    if cfg.get("status") != "experimental":
        raise ValueError("Agent 2 only executes experimental models; no official promotion")
    if not 1 <= len(cfg["factors"]) <= 2:
        raise ValueError("V1 permits one or two justified factors")
    if not cfg["datasets"] or cfg["price_dataset"] not in cfg["datasets"]:
        raise ValueError("Price dataset required")
    for factor in cfg["factors"]:
        for key in ("formula", "unit", "mechanism", "expected_sign", "failure_reason"):
            if not factor.get(key):
                raise ValueError(f"Factor definition requires {key}")
        if factor["dataset"] not in cfg["datasets"]:
            raise ValueError("Missing factor dataset; submit an Agent 1 data request")
        spec = cfg["datasets"][factor["dataset"]]
        if factor["kind"] == "yield_change" and (spec["unit"] != "Percent" or factor["unit"] != "percentage_points"):
            raise ValueError("Yield changes require Percent inputs and percentage_points outputs")
    price = cfg["datasets"][cfg["price_dataset"]]
    if not price.get("positive") or price["calendar"] != cfg["market"]["calendar"]:
        raise ValueError("Target price requires positive levels and matching market calendar")
    if price["calendar"] == "24/7" and price["close_time_utc"] != cfg["market"]["close_time_utc"]:
        raise ValueError("Price and target recording times differ")
    return cfg


def load_config(path):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text(encoding="utf-8"))
    validate_config(cfg)
    for spec in cfg["datasets"].values():
        for key in ("csv", "manifest"):
            spec[key] = str((path.parent / spec[key]).resolve())
    return cfg


def calculate(cfg, library=DEFAULT_LIBRARY):
    validate_config(cfg)
    cards = require_methods(cfg["methods"], library)
    needed = {"no_change": "M001", "ols": "M002", "ridge": "M003"}
    for model in cfg["models"]:
        if needed.get(model["name"]) not in cfg["methods"]:
            raise ValueError("Executable model must cite its method card")
    if "V001" not in cfg["methods"] or "V002" not in cfg["methods"]:
        raise ValueError("Walk-forward and point-in-time cards required")
    frames, checks = {}, {}
    for name, spec in cfg["datasets"].items():
        frames[name], checks[name] = load_snapshot(spec, cfg["access"], cfg["timing"])
    return backtest(frames, cfg), checks, cards


def run_experiment(config_path, output_root, library=DEFAULT_LIBRARY):
    cfg = load_config(config_path)
    destination = Path(output_root) / cfg["contributor"] / cfg["id"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.mkdir(exist_ok=False)  # reserve ID before calculations, including failed attempts
    portable = json.loads(json.dumps(cfg))
    requested = json.loads(json.dumps(cfg))
    for spec in requested["datasets"].values():
        for key in ("csv", "manifest"):
            spec[key] = Path(spec[key]).name
    write_json(destination / "requested_config.json", requested, exclusive=True)
    try:
        # load_snapshot checks permission and manifest dates before CSV access/copy.
        result, checks, cards = calculate(cfg, library)
        inputs = destination / "inputs"
        inputs.mkdir()
        for name, spec in cfg["datasets"].items():
            safe_name(name)
            for key, suffix in (("csv", "csv"), ("manifest", "manifest.json")):
                target = inputs / f"{name}.{suffix}"
                shutil.copyfile(spec[key], target)
                portable["datasets"][name][key] = target.relative_to(destination).as_posix()
        write_json(destination / "config.json", portable, exclusive=True)
        result["predictions"].to_csv(destination / "predictions.csv", index=False)
        write_json(destination / "metrics.json", result["metrics"])
        write_json(destination / "data_checks.json", checks)
        write_json(destination / "audit.json", {k: v for k, v in result.items() if k not in ("predictions", "metrics")})
        versions = {p: importlib.metadata.version(p) for p in ("numpy", "pandas", "exchange-calendars")}
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False).stdout.strip()
        env = {"python": platform.python_version(), "dependencies": versions, "git_commit": commit,
               "random_seed": cfg.get("seed", 0), "agent2_version": "0.1.0",
               "working_tree_dirty": bool(subprocess.run(["git", "status", "--porcelain"], capture_output=True,
                                                         text=True, check=False).stdout.strip()),
               "code_sha256": {p.name: text_digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))},
               "methods": {c["id"]: c["content_sha256"] for c in cards}}
        write_json(destination / "environment.json", env)
        log = {"author": cfg["author"], "contributor": cfg["contributor"],
               "hypothesis": cfg["hypothesis"], "rationale": cfg["rationale"],
               "alternatives": cfg["alternatives"], "factors": cfg["factors"],
               "models": cfg["models"], "methods": cfg["methods"],
               "tools": ["load_snapshot", "factor_at", "backtest", "summarise", "verify_bundle"],
               "reproduction_command": "python -m src.agent2.cli experiment reproduce RUN_DIRECTORY",
               "evaluation": cfg["evaluation"], "training": cfg["training"],
               "status": "experimental", "timing": cfg["timing"],
               "limitations": cfg["limitations"], "failures": result["failed_origins"],
               "recommendation": "Inspect paired errors and sensitivity; no model is group-approved."}
        write_json(destination / "decisions.json", log)
        lines = [f"# {cfg['id']} - {cfg['hypothesis']}", "", f"Author: {cfg['author']}; status: experimental.",
                 f"Timing: {cfg['timing']}. Synthetic data are software evidence only.", "",
                 "| Model | Origins | MAPE (%) | MAE | RMSE |", "|---|---:|---:|---:|---:|"]
        for name, m in result["metrics"].items():
            lines.append(f"| {name} | {m['n']} | {m['mape']:.6g} | {m['mae']:.6g} | {m['rmse']:.6g} |")
        lines += ["", "No significance or group-adoption claim. See audit.json for all failed/excluded origins.",
                  "", "## Limitations", *[f"- {x}" for x in cfg["limitations"]]]
        (destination / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        write_json(destination / "status.json", {"status": "completed", "model_status": "experimental",
                                                "created_at": datetime.now(timezone.utc).isoformat()})
        hashes = {p.relative_to(destination).as_posix(): digest(p) for p in sorted(destination.rglob("*")) if p.is_file()}
        write_json(destination / "integrity.json", hashes, exclusive=True)
        verify_bundle(destination)
    except Exception as exc:
        # Preserve failure, with no absolute input paths or credentials in its record.
        if not (destination / "status.json").exists():
            write_json(destination / "status.json", {"status": "failed", "exception_type": type(exc).__name__,
                                                    "reason": str(exc) if isinstance(exc, (ValueError, KeyError)) else "See local command failure; machine paths omitted",
                                                    "id": cfg["id"], "author": cfg["author"]})
        raise
    return destination


def verify_bundle(folder):
    folder = Path(folder).resolve()
    hashes = json.loads((folder / "integrity.json").read_text())
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {"integrity.json"}
    if set(hashes) != actual:
        raise ValueError("Bundle file inventory mismatch")
    for name, expected in hashes.items():
        p = (folder / name).resolve()
        if not p.is_relative_to(folder) or digest(p) != expected:
            raise ValueError("Bundle integrity mismatch")
    predictions = pd.read_csv(folder / "predictions.csv")
    from .metrics import summarise
    stored = json.loads((folder / "metrics.json").read_text())
    fresh = summarise(predictions)
    for model in stored:
        for metric in ("mape", "mae", "rmse", "median_ape", "mean_signed_error", "worst_ape"):
            if not np.isclose(stored[model][metric], fresh[model][metric], rtol=1e-10, atol=1e-10):
                raise ValueError("Saved metrics do not match predictions")
    return {"verified_files": len(hashes), "models": list(stored)}


def reproduce(folder, library=DEFAULT_LIBRARY):
    folder = Path(folder)
    verify_bundle(folder)
    cfg = load_config(folder / "config.json")
    result, _, cards = calculate(cfg, library)
    env = json.loads((folder / "environment.json").read_text())
    if env["code_sha256"] != {p.name: text_digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))}:
        raise ValueError("Agent 2 code differs; reproduce using the original code version")
    if env["methods"] != {c["id"]: c["content_sha256"] for c in cards}:
        raise ValueError("Method versions differ from the original run")
    old = pd.read_csv(folder / "predictions.csv")
    fresh = result["predictions"]
    if list(zip(old.origin, old.model)) != list(zip(fresh.origin, fresh.model)) or not np.allclose(
            old.predicted, fresh.predicted, rtol=1e-12, atol=1e-10):
        raise ValueError("Reproduction differs; check software versions and input evidence")
    return {"reproduced": True, "forecasts": len(old)}


def index_experiments(root, **filters):
    rows = []
    for status_path in sorted(Path(root).glob("*/*/status.json")):
        path = status_path.parent / "config.json"
        if not path.exists():
            path = status_path.parent / "requested_config.json"
        cfg = json.loads(path.read_text())
        run_status = json.loads(status_path.read_text())["status"]
        item = {"id": cfg["id"], "contributor": cfg["contributor"], "market": cfg["market"]["name"],
                "hypothesis": cfg["hypothesis"], "methods": cfg["methods"] + [m["name"] for m in cfg["models"]],
                "factors": [f["kind"] for f in cfg["factors"]], "status": run_status,
                "path": str(path.parent)}
        if all(not v or str(v).lower() in str(item.get(k, "")).lower() for k, v in filters.items()):
            rows.append(item)
    return rows


def compare(folders):
    tables = []
    for folder in folders:
        verify_bundle(folder)
        f = pd.read_csv(Path(folder) / "predictions.csv")
        tables.append((str(folder), f))
    common = set.intersection(*[set(f.origin) for _, f in tables])
    if not common:
        raise ValueError("No common origins")
    # Check outcomes as well as origin names: different targets/horizons cannot be compared.
    reference = None
    result = {}
    from .metrics import summarise
    for name, frame in tables:
        frame = frame[frame.origin.isin(common)]
        targets = frame[frame.model == "no_change"].sort_values("origin")
        signature = targets[["origin", "target_time", "actual"]].reset_index(drop=True)
        if reference is not None and not reference.equals(signature):
            raise ValueError("Different target definitions or actual values")
        reference = signature
        result[name] = {"metrics": summarise(frame), "common_origins": len(common),
                        "excluded_from_comparison": len(tables[[x[0] for x in tables].index(name)][1].origin.unique()) - len(common)}
    return result
