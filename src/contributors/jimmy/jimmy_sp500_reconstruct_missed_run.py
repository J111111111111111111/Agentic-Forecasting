"""Explicit retrospective reconstruction of a missed daily research run.

Uses the unchanged scheduled fitting functions with a historical information cutoff.
Stores output outside the prospective run ledger and keeps actual execution time.
"""
import argparse
from decimal import Decimal, localcontext
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.agent2.data import digest
from src.contributors.jimmy import jimmy_sp500_prospective_forecasts as scheduled


def reconstruct(raw, cutoff):
    cutoff = pd.Timestamp(cutoff)
    if cutoff.tzinfo is None:
        raise ValueError("Explicit UTC information cutoff required")
    cutoff = cutoff.tz_convert("UTC")
    day = str(cutoff.tz_convert("Europe/London").date())
    if raw.empty or raw.date.max() != day or (raw.date > day).any():
        raise ValueError("Source must end on the historical session, with no later rows")
    frame, cal = scheduled.prepare_frame(raw)
    if cutoff < cal.session_close(day) + pd.Timedelta(hours=1):
        raise ValueError("Information cutoff must follow session close plus one hour")
    if frame.available_time.max() > cutoff:
        raise ValueError("Assumed source availability exceeds information cutoff")
    baseline = frame.iloc[-1]
    forecasts, audits = [], {}
    for horizon in scheduled.HORIZONS:
        fitted = scheduled.fit_states(scheduled.examples(frame, cal, horizon), cutoff)
        if pd.Timestamp(fitted["latest_label_available"]) > cutoff:
            raise ValueError("Unmatured fitting label")
        audits[horizon] = fitted
        target = scheduled.target_day(cal, day, horizon)
        for name, state in fitted["states"].items():
            prediction = float(baseline.value) * (1 + scheduled.predict(state, [float(baseline.momentum)]))
            if not np.isfinite(prediction) or prediction <= 0:
                raise ValueError("Invalid reconstructed prediction")
            with localcontext() as context:
                context.prec = 50
                d = lambda value: Decimal(str(value))
                fractional_return = d(state["intercept"]) + (
                    (d(baseline.momentum) - d(state["mean"][0])) / d(state["scale"][0])
                    * d(state["coefficients"][0]))
                independent = d(baseline.value) * (1 + fractional_return)
                if abs(independent - d(prediction)) > Decimal("0.00000001"):
                    raise ValueError("Independent arithmetic check failed")
            forecasts.append({"model": name, "horizon": horizon, "baseline_date": day,
                "baseline": float(baseline.value), "historical_information_cutoff": str(cutoff),
                "target_date": target, "target_time": str(cal.session_close(target)),
                "prediction": prediction, "unit": "index_points", "retrospective": True,
                "requested_calendar_date": str((pd.Timestamp(day)+pd.Timedelta(days=7)).date())
                    if horizon == "seven_calendar_days" else None})
    return forecasts, audits


def run(artifact, cutoff, output):
    artifact, output = Path(artifact), Path(output)
    if output.exists():
        raise FileExistsError("Use a new output directory to preserve earlier evidence")
    setup = scheduled.ROOT / "setup"
    complete = json.loads((setup / "complete.json").read_text(encoding="utf-8"))
    for name, expected in complete["stage_hashes"].items():
        if digest(setup / name) != expected:
            raise ValueError("Frozen setup integrity changed")
    protocol = json.loads((setup / "protocol.json").read_text(encoding="utf-8"))
    if digest(scheduled.__file__) != protocol["script_sha256"]:
        raise ValueError("Scheduled forecasting code changed")
    metadata = json.loads((artifact / "manifest.json").read_text(encoding="utf-8"))
    quality = json.loads((artifact / "quality.json").read_text(encoding="utf-8"))
    if digest(artifact / "data.csv") != metadata["csv_sha256"]:
        raise ValueError("Acquisition source hash mismatch")
    if any(bool(value) for value in quality["issues"].values()):
        raise ValueError("Acquisition quality issues require investigation")
    executed = pd.Timestamp.now(tz="UTC")
    if pd.Timestamp(cutoff) >= executed:
        raise ValueError("Reconstruction requires a historical cutoff")
    raw = pd.read_csv(artifact / "data.csv")
    forecasts, audits = reconstruct(raw, cutoff)
    output.mkdir(parents=True)
    record = {"author": "Jimmy", "retrospective": True, "research_only": True,
        "actual_generated_at": str(executed), "historical_information_cutoff": str(pd.Timestamp(cutoff)),
        "coefficient_policy": "latest matured observations through historical cutoff; fixed settings",
        "source_csv_sha256": metadata["csv_sha256"], "source_manifest_sha256": digest(artifact / "manifest.json"),
        "source_retrieved_at": metadata["retrieved_at"], "scheduled_script_sha256": digest(scheduled.__file__),
        "reconstruction_script_sha256": digest(__file__), "forecasts": forecasts, "fit_audit": audits,
        "independent_decimal_checks": len(forecasts), "historical_publication_revisions_verified": False,
        "limitation": "Current history retrieved after the missed run may include revisions. Availability is assumed, not certified.",
        "submitted_forecast": False}
    scheduled.write(output / "reconstruction.json", record)
    # Score only already-issued genuine forecasts whose target is the historical
    # session just acquired. Reconstructed rows never enter this scoring loop.
    day = forecasts[0]["baseline_date"]
    actual = float(raw.loc[raw.date == day, "value"].iloc[0])
    scores = []
    for path in sorted((scheduled.ROOT / "runs").glob("*/forecast.json")):
        previous = json.loads(path.read_text(encoding="utf-8"))
        for forecast in previous["forecasts"]:
            if forecast["target_date"] == day:
                scores.append({"source_run": path.parent.name, "issued_at": forecast["origin"],
                    "model": forecast["model"], "horizon": forecast["horizon"], "target_date": day,
                    "prediction": forecast["prediction"], "actual": actual,
                    "ape": 100 * abs(forecast["prediction"]-actual)/actual,
                    "actual_source_sha256": metadata["csv_sha256"]})
    scheduled.write(output / "observed_prior_outcomes.json", {"scores": scores})
    scheduled.write(output / "integrity.json", {p.name: digest(p) for p in output.iterdir() if p.is_file()})
    print(json.dumps({k: v for k, v in record.items() if k != "fit_audit"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    run(args.artifact, args.cutoff, args.output)
