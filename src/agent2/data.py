"""Independent, fail-closed loading of explicitly authorised training snapshots."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import exchange_calendars as xcals
from functools import lru_cache


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def utc(value):
    t = pd.Timestamp(value)
    if t.tzinfo is None:
        raise ValueError("Explicit timezone required")
    return t.tz_convert("UTC")


@lru_cache(maxsize=128)
def _calendar(name, year):
    return xcals.get_calendar(name, start=f"{year - 1}-01-01", end=f"{year + 1}-12-31")


def close_time(day, market):
    day = pd.Timestamp(day).normalize().tz_localize(None)
    if market["calendar"] == "24/7":
        return utc(f"{day.date()}T{market['close_time_utc']}Z")
    cal = _calendar(market["calendar"], day.year)
    if not cal.is_session(day):
        raise ValueError(f"Non-session date: {day.date()}")
    return cal.session_close(day).tz_convert("UTC")


def load_snapshot(spec, access, timing):
    # This declaration is checked BEFORE opening either CSV or manifest.
    if access.get("partition") != "training" or access.get("authorised") is not True:
        raise ValueError("Only explicitly authorised training data may be opened")
    for key in ("csv", "manifest"):
        parts = {p.lower() for p in Path(spec[key]).parts}
        if parts & {"validation", "test", "holdout", "protected"}:
            raise ValueError("Protected data path refused")
    for field in ("sha256", "manifest_sha256", "dataset_id", "unit", "calendar"):
        if not spec.get(field):
            raise ValueError(f"Snapshot requires {field}")
    if digest(spec["manifest"]) != spec["manifest_sha256"]:
        raise ValueError("Manifest hash mismatch")
    meta = json.loads(Path(spec["manifest"]).read_text(encoding="utf-8"))
    start, end = pd.Timestamp(access["start"]).date(), pd.Timestamp(access["end"]).date()
    if start > end:
        raise ValueError("Invalid authorised range")
    if (not meta.get("observation_start") or not meta.get("observation_end") or
            pd.Timestamp(meta["observation_start"]).date() < start or
            pd.Timestamp(meta["observation_end"]).date() > end):
        raise ValueError("Manifest is not a training-only snapshot; CSV remains unopened")
    if meta.get("dataset_id") != spec["dataset_id"] or meta.get("spec", {}).get("unit") != spec["unit"]:
        raise ValueError("Dataset ID or units differ from requested specification")
    if digest(spec["csv"]) != spec["sha256"] or meta.get("csv_sha256") != spec["sha256"]:
        raise ValueError("CSV hash mismatch")
    f = pd.read_csv(spec["csv"], keep_default_na=True)
    if not {"date", "value", "dataset_id", "unit", "source", "available_at"} <= set(f.columns):
        raise ValueError("Agent 1 schema columns missing")
    if f.empty or f.date.duplicated().any() or not f.date.is_monotonic_increasing:
        raise ValueError("Dates must be nonempty, sorted and unique")
    dates = pd.to_datetime(f.date, format="%Y-%m-%d", errors="raise")
    if (dates.dt.date < start).any() or (dates.dt.date > end).any():
        raise ValueError("CSV contains dates outside authorised range")
    if not f.dataset_id.eq(spec["dataset_id"]).all() or not f.unit.eq(spec["unit"]).all():
        raise ValueError("Inconsistent row IDs or units")
    f["value"] = pd.to_numeric(f.value, errors="raise")
    if np.isinf(f.value.to_numpy()).any():
        raise ValueError("Infinite observations refused")
    if spec.get("positive", False) and (f.value.dropna() <= 0).any():
        raise ValueError("Price levels must be positive")
    if timing not in ("strict", "exploratory"):
        raise ValueError("Timing mode must be strict or exploratory")
    if timing == "strict" and (not spec.get("availability_evidence") or
                               not spec.get("vintage_evidence")):
        raise ValueError("Strict mode needs publication AND historical revision evidence")
    events, available, assumed = [], [], 0
    lag = float(spec.get("assumed_delay_hours", 0))
    if not np.isfinite(lag) or lag < 0:
        raise ValueError("Availability delay must be finite and nonnegative")
    for row in f.itertuples():
        if spec["calendar"] == "weekday":
            if pd.Timestamp(row.date).weekday() > 4:
                raise ValueError("Weekend observation in weekday series")
            event = utc(f"{row.date}T{spec['observation_time_utc']}Z")
        else:
            event = close_time(row.date, spec)
        events.append(event)
        if pd.isna(row.available_at) or not str(row.available_at).strip():
            if timing == "strict":
                raise ValueError("Unknown publication time; strict run refused")
            if not spec.get("availability_assumption"):
                raise ValueError("Exploratory mode requires an explicit availability assumption")
            available.append(event + pd.Timedelta(hours=lag))
            assumed += 1
        else:
            published = utc(row.available_at)
            if published < event:
                raise ValueError("Daily observation cannot be available before its recording time")
            available.append(published)
    f["event_time"], f["available_time"] = events, available
    cal = spec["calendar"]
    if cal not in ("weekday", "24/7"):
        sessions = xcals.get_calendar(cal, start=dates.min(), end=dates.max()).sessions
        expected = {str(x.date()) for x in sessions}
    else:
        expected = {str(x.date()) for x in pd.date_range(dates.min(), dates.max(), freq="B" if cal == "weekday" else "D")}
    ordinal = {day: i for i, day in enumerate(sorted(expected))}
    f["calendar_ordinal"] = f.date.map(ordinal)
    report = {"dataset_id": spec["dataset_id"], "csv_sha256": spec["sha256"],
              "manifest_sha256": spec["manifest_sha256"], "rows": len(f),
              "missing_value_dates": f.loc[f.value.isna(), "date"].tolist(),
              "missing_calendar_dates": sorted(expected - set(f.date)),
              "assumed_availability_rows": assumed, "timing": timing,
              "revision_evidence": spec.get("vintage_evidence"),
              "source": sorted(set(f.source.astype(str))),
              "availability_assumption": spec.get("availability_assumption"),
              "warning": "Current-history data may contain revisions; timing assumptions do not establish point-in-time validity."}
    return f, report
