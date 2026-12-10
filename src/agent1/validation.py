import numpy as np
import pandas as pd

COURSEWORK_CUTOFF = "2026-11-13T12:00:00Z"


def cutoff_filter(frame, cutoff=None):
    result = frame.copy()
    result["availability_status"] = "unknown"
    if not cutoff:
        return result, {"cutoff": None, "excluded": [], "unknown": len(result), "verified_point_in_time": False}
    timestamp = pd.Timestamp(cutoff)
    if timestamp.tzinfo is None:
        raise ValueError("Cutoff must include a timezone, e.g. 2026-11-13T12:00:00Z.")
    timestamp = timestamp.tz_convert("UTC")
    available = pd.to_datetime(result["available_at"], utc=True, errors="coerce")
    dates = pd.to_datetime(result["date"], utc=True)
    # Observation dates can rule out future rows, but can never establish availability.
    excluded = (available > timestamp) | (dates > timestamp)
    # Daily market bars on the cutoff date can include post-cutoff trading.
    excluded |= (result["source"].isin(["yahoo", "lseg"]) & dates.eq(timestamp.normalize()))
    result.loc[available.notna() & ~excluded, "availability_status"] = "verified"
    result = result.loc[~excluded].copy()
    unknown = int(result["availability_status"].eq("unknown").sum())
    return result, {"cutoff": timestamp.isoformat(), "excluded": frame.loc[excluded, "date"].tolist(),
                    "unknown": unknown, "verified_point_in_time": bool(len(result)) and unknown == 0}


def validate(frame, spec, start=None, end=None, metadata=None):
    if frame.empty:
        return {"rows": 0, "issues": {"empty_dataset": True}, "warnings": [], "requires_review": True}
    dates = pd.to_datetime(frame["date"])
    values = pd.to_numeric(frame["value"], errors="coerce")
    issues, warnings = {}, []
    issues["duplicates"] = frame.loc[frame["date"].duplicated(keep=False), "date"].tolist()
    issues["incorrect_order"] = not dates.is_monotonic_increasing
    issues["missing_values"] = frame.loc[values.isna(), "date"].tolist()
    issues["nonfinite_values"] = frame.loc[values.notna() & ~np.isfinite(values), "date"].tolist()
    issues["nonnumeric_values"] = frame.loc[frame["value"].notna() & values.isna(), "date"].tolist()
    outside = pd.Series(False, index=frame.index)
    if start:
        outside |= dates < pd.Timestamp(start)
    if end:
        outside |= dates > pd.Timestamp(end)
    issues["outside_range"] = frame.loc[outside, "date"].tolist()
    issues["unit_inconsistency"] = bool((frame["unit"] != spec["unit"]).any())
    if metadata and metadata.get("unit"):
        issues["unit_inconsistency"] |= metadata["unit"].lower() != spec["unit"].lower()
    issues["frequency_mismatch"] = bool(metadata and metadata.get("frequency") and
        metadata["frequency"] != {"daily":"D", "weekly":"W", "monthly":"M", "quarterly":"Q", "annual":"A"}.get(spec["frequency"]))
    low, high = start or frame["date"].min(), end or frame["date"].max()
    expected = pd.DatetimeIndex([])
    calendar_verified = False
    if spec.get("calendar"):
        try:
            import exchange_calendars as xc
            cal = xc.get_calendar(spec["calendar"], start=pd.Timestamp(low) - pd.Timedelta(days=14),
                                  end=pd.Timestamp(high) + pd.Timedelta(days=14))
            expected = cal.sessions_in_range(low, high).tz_localize(None)
            calendar_verified = True
        except Exception:
            warnings.append("Exchange calendar unavailable for this range; gaps are unclassified.")
    elif spec["frequency"] == "daily":
        expected = pd.bdate_range(low, high)
        warnings.append("Weekday gaps are candidates only: source-specific holidays/nonpublication days are unknown.")
    elif spec["frequency"] in ("monthly", "quarterly", "annual"):
        freq = {"monthly":"M", "quarterly":"Q", "annual":"Y"}[spec["frequency"]]
        expected_periods = pd.period_range(low, high, freq=freq)
        issues["missing_periods"] = expected_periods.difference(pd.PeriodIndex(dates, freq=freq)).astype(str).tolist()
    else:
        warnings.append("No verified release calendar; frequency gap checks limited.")
    issues["unexpected_gaps" if calendar_verified else "unclassified_gaps"] = expected.difference(pd.DatetimeIndex(dates)).strftime("%Y-%m-%d").tolist()
    calendar_info = {"verified": calendar_verified}
    if calendar_verified:
        non_session = ~dates.isin(expected)
        calendar_info["missing_on_non_session_days"] = frame.loc[non_session & values.isna(), "date"].tolist()
        issues["missing_values"] = frame.loc[~non_session & values.isna(), "date"].tolist()
        calendar_info["observations_on_non_session_days"] = frame.loc[non_session & values.notna(), "date"].tolist()
    changes = values.pct_change(fill_method=None).abs()
    issues["suspicious_jumps"] = frame.loc[changes > spec.get("jump_threshold", 0.2), "date"].tolist()
    warnings.append("Jump threshold is a review heuristic; observations are retained.")
    return {"rows": len(frame), "issues": issues, "warnings": warnings, "calendar": calendar_info,
            "requires_review": any(bool(v) for v in issues.values())}
