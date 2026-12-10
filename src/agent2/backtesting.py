"""Explicit-origin, label-aware walk-forward engine, independent of provider access."""
import numpy as np
import pandas as pd
from .data import close_time, utc
from .factors import factor_at
from .models import ReturnModel
from .metrics import summarise


def build_examples(datasets, cfg):
    price = datasets[cfg["price_dataset"]]
    market = cfg["market"]
    examples, excluded = [], []
    horizon = cfg["horizon_days"]
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 1:
        raise ValueError("Positive integer horizon_days required")
    origins = [utc(x) for x in cfg["origins"]]
    if origins != sorted(set(origins)):
        raise ValueError("Origins must be unique and chronological")
    for origin in origins:
        try:
            target_day = (origin + pd.Timedelta(days=horizon)).date()
            target_time = close_time(target_day, market)  # holidays explicitly excluded, not shifted
            past = price[(price.event_time <= origin) & (price.available_time <= origin)]
            if past.empty or not np.isfinite(past.value.iloc[-1]):
                raise ValueError("Latest available price missing")
            base = past.iloc[-1]
            if origin - base.event_time > pd.Timedelta(days=cfg.get("max_price_staleness_days", 7)):
                raise ValueError("Base price stale")
            target = price[price.event_time == target_time]
            if len(target) != 1 or not np.isfinite(target.value.iloc[0]):
                raise ValueError("Exact target close missing")
            x, feature_times = [], []
            for factor in cfg["factors"]:
                value, timestamp = factor_at(datasets[factor["dataset"]], origin, factor)
                x.append(value)
                feature_times.append(timestamp)
            actual = float(target.value.iloc[0])
            examples.append({"origin": origin, "target_time": target_time,
                             "label_available_at": target.available_time.iloc[0],
                             "base_event_time": base.event_time, "base_available_at": base.available_time,
                             "base": float(base.value), "actual": actual,
                             "y": actual / float(base.value) - 1, "x": x,
                             "feature_available_at": feature_times})
        except ValueError as exc:
            excluded.append({"origin": str(origin), "reason": str(exc)})
    return examples, excluded


def eligible_training(examples, origin, policy):
    rows = [e for e in examples if e["origin"] < origin and e["label_available_at"] <= origin]
    if policy["kind"] == "rolling":
        window = policy["window_origins"]
        if not isinstance(window, int) or isinstance(window, bool) or window < 1:
            raise ValueError("Positive rolling window required")
        rows = rows[-window:]
    elif policy["kind"] != "expanding":
        raise ValueError("Only expanding and rolling windows are implemented")
    return rows


def backtest(datasets, cfg):
    models = cfg["models"]
    names = [m["name"] for m in models]
    if len(set(names)) != len(names) or "no_change" not in names or len(models) > 8:
        raise ValueError("Unique model names including no_change required; maximum eight")
    retrain = cfg.get("retrain_every", 1)
    min_train = cfg["training"]["min_origins"]
    if not isinstance(retrain, int) or isinstance(retrain, bool) or retrain < 1:
        raise ValueError("Positive integer retraining frequency required")
    if not isinstance(min_train, int) or isinstance(min_train, bool) or min_train < len(cfg["factors"]) + 2:
        raise ValueError("Minimum training origins must exceed parameter count")
    examples, excluded = build_examples(datasets, cfg)
    records, failures, fitted, fit_audit = [], [], {}, []
    eval_start, eval_end = utc(cfg["evaluation"]["start"]), utc(cfg["evaluation"]["end"])
    if eval_start > eval_end:
        raise ValueError("Evaluation end precedes start")
    eligible_count = 0
    for e in examples:
        if not eval_start <= e["origin"] <= eval_end:
            continue
        train = eligible_training(examples, e["origin"], cfg["training"])
        if len(train) < min_train:
            excluded.append({"origin": str(e["origin"]), "reason": "Insufficient matured training labels"})
            continue
        pending, candidate_fitted, audit = [], dict(fitted), []
        try:
            for spec in models:
                name = spec["name"]
                if name not in fitted or eligible_count % retrain == 0:
                    model = ReturnModel(name, spec.get("alpha", 1.0)).fit(
                        [t["x"] for t in train], [t["y"] for t in train])
                    candidate_fitted[name] = (model, e["origin"])
                    audit.append({"origin": str(e["origin"]), "name": name,
                                  "train_origins": [str(t["origin"]) for t in train],
                                  "latest_label_available": str(max(t["label_available_at"] for t in train)),
                                  "state": model.state()})
                model, fit_origin = candidate_fitted[name]
                predicted_return = float(model.predict([e["x"]])[0])
                prediction = e["base"] * (1 + predicted_return)
                if not np.isfinite(prediction) or prediction <= 0:
                    raise ValueError(f"{name}: invalid predicted level")
                pending.append({k: str(e[k]) for k in ("origin", "target_time", "label_available_at",
                                                       "base_event_time", "base_available_at")} |
                               {"model": name, "base": e["base"], "actual": e["actual"],
                                "predicted": prediction, "predicted_return": predicted_return,
                                "fit_origin": str(fit_origin), "n_train": len(train),
                                "feature_values": e["x"], "feature_available_at": e["feature_available_at"]})
            fitted = candidate_fitted
            fit_audit.extend(audit)
            records.extend(pending)
        except (ValueError, np.linalg.LinAlgError) as exc:
            # All models lose the origin together; preserve reason, never cherry-pick a sample.
            failures.append({"origin": str(e["origin"]), "reason": str(exc)})
        eligible_count += 1
    predictions = pd.DataFrame(records)
    return {"predictions": predictions, "metrics": summarise(predictions),
            "excluded_origins": excluded, "failed_origins": failures, "fit_audit": fit_audit,
            "attempted_specifications": len(models), "hyperparameter_search": False,
            "warning": "Descriptive paired errors only; no independence or significance claim. Overlapping horizons can produce dependent errors."}
