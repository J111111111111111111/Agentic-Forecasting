"""Percentage metrics are percentage points, not fractions; error = forecast - actual."""
import numpy as np
import pandas as pd


def accuracy(actual, predicted):
    a, p = np.asarray(actual, float), np.asarray(predicted, float)
    if a.ndim != 1 or p.shape != a.shape or len(a) == 0:
        raise ValueError("Nonempty paired vectors required")
    if not np.isfinite(a).all() or not np.isfinite(p).all() or (a <= 0).any():
        raise ValueError("Percentage evaluation requires finite positive actual levels")
    e = p - a
    ape = 100 * np.abs(e) / a
    return {"n": len(a), "mape": float(ape.mean()), "mae": float(np.abs(e).mean()),
            "rmse": float(np.sqrt(np.mean(e**2))), "median_ape": float(np.median(ape)),
            "mean_signed_error": float(e.mean()), "worst_ape": float(ape.max()),
            "error_quantiles": {str(q): float(np.quantile(e, q)) for q in (.05, .25, .5, .75, .95)},
            "ape_quantiles": {str(q): float(np.quantile(ape, q)) for q in (.5, .9, .95, .99)}}


def summarise(predictions):
    if predictions.empty:
        raise ValueError("No comparable forecasts; inspect exclusions and failures")
    if predictions.duplicated(["origin", "model"]).any():
        raise ValueError("Duplicate model/origin pairs")
    result = {}
    benchmark = predictions[predictions.model == "no_change"].set_index("origin")
    for name, rows in predictions.groupby("model", sort=True):
        rows = rows.set_index("origin")
        if set(rows.index) != set(benchmark.index):
            raise ValueError("All models must use identical origins")
        stats = accuracy(rows.actual, rows.predicted)
        base = accuracy(benchmark.actual, benchmark.predicted)["mape"]
        stats["relative_mape_improvement_pct"] = None if base == 0 else 100 * (base - stats["mape"]) / base
        stats["by_year"] = {}
        for year, group in rows.groupby(pd.to_datetime(rows.index, utc=True).year):
            stats["by_year"][str(year)] = accuracy(group.actual, group.predicted)
        result[name] = stats
    return result
