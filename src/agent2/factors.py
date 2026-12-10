"""Causal as-of factors. Missing observations are never silently filled or dropped."""
import numpy as np
import pandas as pd


KINDS = ("momentum", "log_return", "yield_change", "moving_average_gap", "volatility")


def factor_at(frame, origin, definition):
    kind, n = definition["kind"], definition["lookback"]
    if kind not in KINDS or isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("Supported factor and positive integer lookback required")
    rows = frame[(frame.available_time <= origin) & (frame.event_time <= origin)]
    lag = definition.get("lag_observations", 0)
    if isinstance(lag, bool) or not isinstance(lag, int) or lag < 0:
        raise ValueError("Lag must be a nonnegative integer")
    if lag:
        rows = rows.iloc[:-lag]
    if len(rows) < n + 1:
        raise ValueError("Insufficient factor history")
    rows = rows.iloc[-(n + 1):]
    if "calendar_ordinal" in rows and not np.all(np.diff(rows.calendar_ordinal) == 1):
        raise ValueError("Missing calendar observations inside factor lookback")
    if origin - rows.event_time.iloc[-1] > pd.Timedelta(days=definition.get("max_staleness_days", 7)):
        raise ValueError("Factor input is stale")
    v = rows.value.to_numpy(float)
    if not np.isfinite(v).all():
        raise ValueError("Missing factor input; no imputation authorised")
    if kind == "yield_change":
        value = v[-1] - v[0]  # percentage points when inputs are percent
    else:
        if (v <= 0).any():
            raise ValueError("Return factors require positive prices")
        if kind == "momentum":
            value = v[-1] / v[0] - 1
        elif kind == "log_return":
            value = np.log(v[-1] / v[0])
        elif kind == "moving_average_gap":
            value = v[-1] / v[-n:].mean() - 1
        else:
            if n < 2:
                raise ValueError("Sample volatility requires at least two returns")
            value = np.std(np.diff(np.log(v)), ddof=1)  # daily, NOT annualised
    return float(value), str(rows.available_time.max())
