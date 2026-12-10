"""Frozen-state forecasting with strict input-time, approval and integrity checks."""
from datetime import datetime, timezone
from decimal import Decimal, localcontext
import hashlib
import importlib.metadata
import json
import math
import platform
from pathlib import Path
import re
import shutil
import numpy as np
import pandas as pd
import exchange_calendars as xcals
from src.agent2.data import close_time, utc, digest
from src.agent2.factors import factor_at, KINDS
from src.agent2.library import text_digest
from src.agent2.models import ReturnModel


def read_json(path):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("Duplicate JSON key")
            result[k] = v
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite JSON constant")))


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, allow_nan=False, default=str)
        stream.write("\n")


def spec_hash(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode("utf-8")).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}", value):
        raise ValueError("Unsafe identifier")
    return value


def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Finite numerical parameter required")
    return float(value)


def validate_spec(spec):
    identifier(spec["model_id"])
    if spec["version"] != 1 or spec["refit_policy"] != "frozen_only":
        raise ValueError("V1 executes frozen parameters only; refitting is unsupported")
    if spec["usage"] not in ("approved_forecast", "synthetic_demo"):
        raise ValueError("Unknown model usage")
    horizon = spec["horizon_calendar_days"]
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("Positive integer forecast horizon required")
    weekday = spec["origin_rule"]["weekday"]
    if isinstance(weekday, bool) or not isinstance(weekday, int) or not 0 <= weekday <= 6:
        raise ValueError("Valid frozen origin weekday required")
    datetime.strptime(spec["origin_rule"]["time_utc"], "%H:%M:%S")
    if not spec.get("author") or not spec.get("source_experiment_reference"):
        raise ValueError("Model authorship and exact research reference required")
    trained, frozen = utc(spec["trained_through"]), utc(spec["frozen_at"])
    if trained > frozen:
        raise ValueError("Model frozen before its training outcomes existed")
    factors = spec["factors"]
    if not 0 <= len(factors) <= 2 or len({f["name"] for f in factors}) != len(factors):
        raise ValueError("At most two uniquely named factors supported")
    for name, dataset in spec["datasets"].items():
        identifier(name)
        for key in ("dataset_id", "provider", "identifier", "unit", "calendar"):
            if not dataset.get(key):
                raise ValueError(f"Dataset contract requires {key}")
        permitted = ("synthetic",) if spec["usage"] == "synthetic_demo" else ("yahoo", "fred", "lseg")
        if dataset["provider"] not in permitted:
            raise ValueError("Source provider is not approved for this execution mode")
        if finite(dataset["max_staleness_days"]) <= 0:
            raise ValueError("Positive staleness bound required")
    price = spec["datasets"][spec["price_dataset"]]
    if not price.get("positive") or price["unit"] != "index_points":
        raise ValueError("V1 forecasts positive price-index levels in index_points")
    if price["calendar"] != spec["market"]["calendar"]:
        raise ValueError("Price and target calendars differ")
    if spec["usage"] == "approved_forecast":
        if spec["market"]["target_definition"] != "official_price_index_close":
            raise ValueError("Official price-index closing target required")
        if spec["market"]["name"] == "SP500" and (price["identifier"] not in ("^GSPC", ".SPX") or price["calendar"] != "XNYS"):
            raise ValueError("S&P 500 contract cannot silently substitute an ETF or another index")
    for f in factors:
        identifier(f["name"])
        if f["kind"] not in KINDS or f["dataset"] not in spec["datasets"]:
            raise ValueError("Unsupported factor or missing dataset")
        if isinstance(f["lookback"], bool) or not isinstance(f["lookback"], int) or f["lookback"] < 1:
            raise ValueError("Positive factor lookback required")
        for key in ("formula", "unit", "rationale"):
            if not f.get(key):
                raise ValueError(f"Frozen factor requires {key}")
        ds = spec["datasets"][f["dataset"]]
        if f["kind"] == "yield_change" and (ds["unit"] != "Percent" or f["unit"] != "percentage_points"):
            raise ValueError("Yield changes require percent inputs and percentage-point outputs")
        if finite(f["max_staleness_days"]) <= 0:
            raise ValueError("Positive factor staleness bound required")
    state = spec["state"]  # Directly compatible with Agent 2 ReturnModel.state().
    if state["model"] not in ("no_change", "ols", "ridge"):
        raise ValueError("Unsupported frozen model")
    for name in ("mean", "scale", "coefficients"):
        if len(state[name]) != len(factors):
            raise ValueError("Frozen state/factor dimensionality mismatch")
        for value in state[name]:
            finite(value)
    if any(x <= 0 for x in state["scale"]):
        raise ValueError("Frozen scales must be positive")
    finite(state["intercept"])
    if finite(state.get("alpha", 0)) < 0:
        raise ValueError("Negative regularisation parameter")
    if state["model"] == "no_change" and (state["intercept"] != 0 or any(state["coefficients"])):
        raise ValueError("No-change state must predict zero return")


def validate_approval(spec, approval, cutoff):
    if approval["spec_sha256"] != spec_hash(spec):
        raise ValueError("Approval does not match exact frozen specification")
    if spec["usage"] == "synthetic_demo":
        if approval.get("status") != "synthetic_fixture" or approval.get("scope") != "software_demo_only":
            raise ValueError("Synthetic demo requires an explicitly labelled non-human fixture")
    elif (approval.get("status") != "group_approved" or approval.get("scope") != "frozen_model_execution" or
          approval.get("group_approval_attested") is not True or not approval.get("decision_reference") or
          not isinstance(approval.get("approved_by"), list) or not approval["approved_by"] or
          not all(isinstance(x, str) and x.strip() for x in approval["approved_by"])):
        raise ValueError("Explicit group decision, identified approvers and exact-spec approval required")
    if utc(approval["approved_at"]) > cutoff or utc(approval["approved_at"]) < utc(spec["frozen_at"]):
        raise ValueError("Approval must follow freezing and precede the information cutoff")


def event_time(day, contract):
    if not isinstance(day, str) or datetime.strptime(day, "%Y-%m-%d").date().isoformat() != day:
        raise ValueError("Canonical daily observation date required")
    if contract["calendar"] == "weekday":
        if pd.Timestamp(day).weekday() > 4:
            raise ValueError("Weekend observation in weekday dataset")
        return utc(f"{day}T{contract['observation_time_utc']}Z")
    return close_time(day, contract)


def load_input(files, contract, cutoff, synthetic):
    for key in ("csv", "manifest"):
        if {p.lower() for p in Path(files[key]).resolve().parts} & {"test", "validation", "holdout", "protected"}:
            raise ValueError("Protected data path refused before opening")
    if digest(files["manifest"]) != files["manifest_sha256"]:
        raise ValueError("Manifest checksum mismatch")
    meta = read_json(files["manifest"])
    if meta.get("partition") in ("validation", "test", "holdout", "protected"):
        raise ValueError("Protected manifest refused before CSV access")
    if (meta["dataset_id"] != contract["dataset_id"] or meta["spec"]["unit"] != contract["unit"] or
            meta["spec"]["provider"] != contract["provider"]):
        raise ValueError("Manifest differs from frozen input contract")
    actual_id = meta["spec"].get("symbol") or meta["spec"].get("series_id") or meta["spec"].get("identifier")
    if actual_id != contract["identifier"]:
        raise ValueError("Provider identifier differs from approved contract")
    if event_time(meta["observation_end"], contract) > cutoff:
        raise ValueError("Snapshot includes unfinished/post-cutoff observations; CSV not opened")
    if not files.get("availability_evidence") or not files.get("revision_evidence"):
        raise ValueError("Publication and revision/vintage evidence are required; no assumed lags")
    if meta["csv_sha256"] != files["csv_sha256"] or digest(files["csv"]) != files["csv_sha256"]:
        raise ValueError("CSV checksum mismatch")
    f = pd.read_csv(files["csv"], float_precision="round_trip")
    required = {"date", "value", "unit", "dataset_id", "source", "available_at", "availability_status"}
    if not required <= set(f.columns) or f.empty or f.date.duplicated().any() or not f.date.is_monotonic_increasing:
        raise ValueError("Invalid Agent 1 schema, ordering or duplicate dates")
    if f.date.iloc[0] != meta["observation_start"] or f.date.iloc[-1] != meta["observation_end"]:
        raise ValueError("Manifest/CSV date bounds differ")
    if not f.dataset_id.eq(contract["dataset_id"]).all() or not f.unit.eq(contract["unit"]).all():
        raise ValueError("Row identifier or units mismatch")
    if not f.source.eq(contract["provider"]).all() or (synthetic and contract["provider"] != "synthetic"):
        raise ValueError("Source mismatch; demo cannot access real provider data")
    if not synthetic and contract["provider"] == "synthetic":
        raise ValueError("Synthetic data cannot produce an approved forecast")
    if not f.availability_status.eq("verified").all() or f.available_at.isna().any():
        raise ValueError("Unknown publication availability refused")
    f["value"] = pd.to_numeric(f.value, errors="raise")
    if not np.isfinite(f.value).all() or (contract.get("positive") and (f.value <= 0).any()):
        raise ValueError("Missing/nonfinite/invalid input values; no imputation allowed")
    f["event_time"] = [event_time(day, contract) for day in f.date]
    f["available_time"] = [utc(t) for t in f.available_at]
    if (f.available_time < f.event_time).any() or (f.available_time > cutoff).any():
        raise ValueError("Publication precedes recording or follows cutoff")
    if (f.event_time > cutoff).any():
        raise ValueError("Post-cutoff event refused")
    if cutoff - f.event_time.iloc[-1] > pd.Timedelta(days=contract["max_staleness_days"]):
        raise ValueError("Input snapshot is stale")
    if contract["calendar"] == "weekday":
        expected = pd.date_range(f.date.iloc[0], f.date.iloc[-1], freq="B")
    else:
        expected = xcals.get_calendar(contract["calendar"], start=f.date.iloc[0], end=f.date.iloc[-1]).sessions
    ordinals = {str(t.date()): i for i, t in enumerate(expected)}
    f["calendar_ordinal"] = f.date.map(ordinals)
    return f, {"dataset_id": contract["dataset_id"], "rows": len(f), "csv_sha256": files["csv_sha256"],
               "manifest_sha256": files["manifest_sha256"], "last_event": str(f.event_time.iloc[-1]),
               "last_available": str(f.available_time.max()), "availability_evidence": files["availability_evidence"],
               "revision_evidence": files["revision_evidence"],
               "caution": "Evidence assertions require human source review; timestamps cannot prove absence of revisions"}


def calculate(spec, approval, request, now=None):
    validate_spec(spec)
    if request.get("data_access_authorised") is not True:
        raise ValueError("Explicit access authorisation required")
    cutoff, target = utc(request["cutoff"]), utc(request["target"])
    if (cutoff.weekday() != spec["origin_rule"]["weekday"] or
            cutoff.strftime("%H:%M:%S") != spec["origin_rule"]["time_utc"] or cutoff.microsecond or cutoff.nanosecond):
        raise ValueError("Cutoff differs from frozen origin convention")
    if cutoff >= target or utc(spec["frozen_at"]) > cutoff:
        raise ValueError("Frozen model must predate cutoff, and target must follow cutoff")
    synthetic = spec["usage"] == "synthetic_demo"
    if request["mode"] != spec["usage"]:
        raise ValueError("Request mode and approved specification usage differ")
    if not synthetic and cutoff > utc(now or datetime.now(timezone.utc)):
        raise ValueError("Cannot execute an approved forecast before its cutoff arrives")
    if target != close_time(target.date(), spec["market"]):
        raise ValueError("Target must be the exact configured market session close")
    if target.date() != (cutoff + pd.Timedelta(days=spec["horizon_calendar_days"])).date():
        raise ValueError("Requested horizon differs from frozen specification")
    if not synthetic and request.get("purpose") == "submission":
        if cutoff != utc("2026-11-13T12:00:00Z") or target.date().isoformat() != "2026-11-20":
            raise ValueError("Submission must use the coursework cutoff and target")
    validate_approval(spec, approval, cutoff)
    if set(request["inputs"]) != set(spec["datasets"]):
        raise ValueError("Exact approved input set required; no substitutions")
    frames, checks = {}, {}
    for name, contract in spec["datasets"].items():
        frames[name], checks[name] = load_input(request["inputs"][name], contract, cutoff, synthetic)
    price = frames[spec["price_dataset"]].iloc[-1]
    values, feature_audit = [], []
    for factor in spec["factors"]:
        v, published = factor_at(frames[factor["dataset"]], cutoff, factor)
        values.append(v)
        feature_audit.append({"name": factor["name"], "value": v, "unit": factor["unit"], "latest_available": published})
    state = spec["state"]
    model = ReturnModel(state["model"], state.get("alpha", 0))
    model.mean_, model.scale_, model.coef_ = [np.asarray(state[k], dtype=float) for k in ("mean", "scale", "coefficients")]
    model.intercept_ = state["intercept"]
    expected_return = float(model.predict([values])[0])
    base = float(price.value)
    point = base * (1 + expected_return)
    with localcontext() as ctx:
        ctx.prec = 40
        D = lambda v: Decimal(str(v))
        independently_calculated = D(base) * (1 + D(state["intercept"]) + sum(
            ((D(x) - D(m)) / D(s)) * D(b) for x, m, s, b in zip(values, state["mean"], state["scale"], state["coefficients"])))
    if not math.isfinite(point) or point <= 0 or not math.isclose(point, float(independently_calculated), rel_tol=1e-12, abs_tol=1e-9):
        raise ValueError("Invalid forecast or independent arithmetic check failed")
    return {"status": "synthetic_demo_only" if synthetic else "calculated_pending_human_submission_review",
            "model_id": spec["model_id"], "spec_sha256": spec_hash(spec), "cutoff": str(cutoff), "target": str(target),
            "point_forecast": point, "unit": "index_points", "unchanged_price_benchmark": base,
            "expected_return": expected_return, "change_from_benchmark": point - base,
            "independent_decimal_forecast": str(independently_calculated), "arithmetic_check_passed": True,
            "base_event_time": str(price.event_time), "base_available_at": str(price.available_time),
            "features": feature_audit, "inputs": checks,
            "human_submission_approved": False, "market_selected_by_agent": False}


def source_hashes():
    paths = list(Path(__file__).parent.glob("*.py"))
    from src.agent2 import data, factors, models, library
    paths += [Path(m.__file__) for m in (data, factors, models, library)]
    return {f"{p.parent.name}/{p.name}": text_digest(p) for p in sorted(paths)}


def resolve_request(path):
    path = Path(path).resolve()
    request = read_json(path)
    for key in ("spec", "approval"):
        request[key] = str((path.parent / request[key]).resolve())
    for value in request["inputs"].values():
        for key in ("csv", "manifest"):
            value[key] = str((path.parent / value[key]).resolve())
    return request


def run(request_path, output):
    request = resolve_request(request_path)
    identifier(request["run_id"])
    folder = Path(output) / request["run_id"]
    folder.mkdir(parents=True, exist_ok=False)
    try:
        spec, approval = read_json(request["spec"]), read_json(request["approval"])
        result = calculate(spec, approval, request)
        inputs = folder / "inputs"
        inputs.mkdir()
        for name, value in request["inputs"].items():
            identifier(name)
            for key, suffix in (("csv", "csv"), ("manifest", "manifest.json")):
                dest = inputs / f"{name}.{suffix}"
                shutil.copyfile(value[key], dest)
                expected_hash = value["csv_sha256"] if key == "csv" else value["manifest_sha256"]
                if digest(dest) != expected_hash:
                    raise ValueError("Input changed while freezing run artifacts")
                value[key] = dest.relative_to(folder).as_posix()
        request["spec"], request["approval"] = "model.json", "approval.json"
        write_json(folder / "model.json", spec)
        write_json(folder / "approval.json", approval)
        write_json(folder / "request.json", request)
        write_json(folder / "forecast.json", result)
        write_json(folder / "environment.json", {"agent3_version": "0.1.0", "python": platform.python_version(), "source_hashes": source_hashes(),
            "packages": {k: importlib.metadata.version(k) for k in ("numpy", "pandas", "exchange-calendars")}})
        (folder / "report.md").write_text(
            f"# Agent 3 forecast record\n\nStatus: {result['status']}\n\n"
            f"Point forecast: {result['point_forecast']:.10g} index points.\n"
            f"Unchanged-price benchmark: {result['unchanged_price_benchmark']:.10g}.\n"
            f"Cutoff: {result['cutoff']}; target: {result['target']}.\n\n"
            "Frozen parameters only. Independent decimal arithmetic checked.\n"
            "Human review remains required before submission; synthetic demonstrations are not market forecasts.\n",
            encoding="utf-8")
        write_json(folder / "integrity.json", {p.relative_to(folder).as_posix(): digest(p)
                   for p in sorted(folder.rglob("*")) if p.is_file()})
        verify(folder)
    except Exception as exc:
        if not (folder / "integrity.json").exists():
            write_json(folder / "failure.json", {"status": "failed", "exception_type": type(exc).__name__,
                                                "no_official_forecast_created": True})
        raise
    return folder


def verify(folder):
    folder = Path(folder).resolve()
    hashes = read_json(folder / "integrity.json")
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {"integrity.json"}
    if set(hashes) != actual:
        raise ValueError("Artifact inventory mismatch")
    for name, expected in hashes.items():
        path = (folder / name).resolve()
        if not path.is_relative_to(folder) or digest(path) != expected:
            raise ValueError("Artifact integrity mismatch")
    return {"verified_files": len(hashes)}


def reproduce(folder):
    folder = Path(folder)
    verify(folder)
    if read_json(folder / "environment.json")["source_hashes"] != source_hashes():
        raise ValueError("Code changed; use the original source version")
    request = resolve_request(folder / "request.json")
    fresh = calculate(read_json(request["spec"]), read_json(request["approval"]), request)
    if fresh != read_json(folder / "forecast.json"):
        raise ValueError("Reproduced forecast differs")
    return {"reproduced": True, "status": fresh["status"], "point_forecast": fresh["point_forecast"]}
