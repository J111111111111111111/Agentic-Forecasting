"""Offline synthetic fixtures only. No real training, validation or test datasets."""
import copy
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from src.agent2.data import load_snapshot, digest, close_time, utc
from src.agent2.factors import factor_at
from src.agent2.models import ReturnModel
from src.agent2.metrics import accuracy
from src.agent2.backtesting import build_examples, backtest, eligible_training
from src.agent2.records import run_experiment, reproduce, verify_bundle, compare, validate_config, write_json
from src.agent2.library import approve, propose, require_methods, DEFAULT_LIBRARY
from src.agent2.cli import main


@pytest.fixture
def cfg(tmp_path):
    dates = pd.date_range("2017-01-01", "2018-12-31", freq="D")
    rng = np.random.default_rng(42)
    prices = 100 * np.exp(np.cumsum(rng.normal(.0002, .006, len(dates))))
    csv, manifest = tmp_path / "prices.csv", tmp_path / "manifest.json"
    f = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "value": prices,
                      "dataset_id": "synthetic_price", "unit": "index_points", "source": "synthetic",
                      "available_at": dates.strftime("%Y-%m-%dT21:00:00Z")})
    f.to_csv(csv, index=False)
    write_json(manifest, {"dataset_id": "synthetic_price", "spec": {"unit": "index_points"},
                         "observation_start": "2017-01-01", "observation_end": "2018-12-31", "csv_sha256": digest(csv)})
    return {"id": "SYNTHETIC-001", "contributor": "jimmy", "author": "Jimmy", "status": "experimental",
            "hypothesis": "Software demonstration, not empirical evidence", "rationale": "Check bounded models",
            "alternatives": ["More complex models deferred"], "limitations": ["Synthetic data are not financial evidence"],
            "methods": ["M001", "M002", "M003", "V001", "V002", "V003"], "seed": 42,
            "access": {"partition": "training", "authorised": True, "start": "2017-01-01", "end": "2018-12-31"},
            "timing": "strict", "datasets": {"price": {"csv": str(csv), "manifest": str(manifest),
                "sha256": digest(csv), "manifest_sha256": digest(manifest), "dataset_id": "synthetic_price",
                "unit": "index_points", "positive": True, "calendar": "24/7", "close_time_utc": "21:00:00",
                "availability_evidence": "Explicit synthetic clock", "vintage_evidence": "Synthetic immutable construction"}},
            "price_dataset": "price", "market": {"name": "Synthetic", "calendar": "24/7", "close_time_utc": "21:00:00"},
            "origins": [str(t) for t in pd.date_range("2017-01-13T12:00:00Z", "2018-12-14T12:00:00Z", freq="W-FRI")],
            "horizon_days": 7, "factors": [{"kind": "momentum", "dataset": "price", "lookback": 5,
                "formula": "P_t/P_(t-5)-1", "unit": "fraction", "mechanism": "Hypothetical persistence",
                "expected_sign": "Uncertain", "failure_reason": "Reversal or noise"}],
            "models": [{"name": "no_change"}, {"name": "ols"}, {"name": "ridge", "alpha": 1.0}],
            "training": {"kind": "expanding", "min_origins": 12},
            "evaluation": {"start": "2017-08-01T00:00:00Z", "end": "2018-12-14T12:00:00Z"}}


def loaded(cfg):
    return {"price": load_snapshot(cfg["datasets"]["price"], cfg["access"], cfg["timing"])[0]}


def refresh(cfg):
    spec = cfg["datasets"]["price"]
    spec["sha256"] = digest(spec["csv"])
    m = json.loads(Path(spec["manifest"]).read_text())
    m["csv_sha256"] = spec["sha256"]
    write_json(spec["manifest"], m)
    spec["manifest_sha256"] = digest(spec["manifest"])


def test_friday_noon_excludes_friday_close(cfg):
    examples, _ = build_examples(loaded(cfg), cfg)
    assert examples[0]["base_event_time"] < examples[0]["origin"]
    assert examples[0]["base_event_time"].dayofweek == 3
    assert examples[0]["target_time"].dayofweek == 4
    assert examples[0]["target_time"].hour == 21


def test_label_maturity(cfg):
    examples, _ = build_examples(loaded(cfg), cfg)
    selected = eligible_training(examples, examples[3]["origin"], cfg["training"])
    assert all(x["label_available_at"] <= examples[3]["origin"] for x in selected)
    assert examples[2] not in selected  # previous origin's Friday-close label is still unknown at noon


def test_future_price_changes_do_not_change_past_predictions(cfg):
    frames = loaded(cfg)
    before = backtest(frames, cfg)["predictions"]
    cut = utc("2018-06-01T12:00:00Z")
    frames["price"].loc[frames["price"].event_time > cut, "value"] *= 7
    after = backtest(frames, cfg)["predictions"]
    a, b = before[before.origin < str(cut)], after[after.origin < str(cut)]
    np.testing.assert_allclose(a.predicted, b.predicted)


def test_rolling_window_and_retraining(cfg):
    cfg["training"].update(kind="rolling", window_origins=15)
    cfg["retrain_every"] = 3
    result = backtest(loaded(cfg), cfg)
    assert all(len(x["train_origins"]) <= 15 for x in result["fit_audit"])
    p = result["predictions"].query("model=='ridge'")
    assert len(set(p.fit_origin)) < len(p)


@pytest.mark.parametrize("kind,expected", [("momentum", .5), ("log_return", np.log(1.5)), ("yield_change", 1.0)])
def test_factor_formula(kind, expected):
    f = pd.DataFrame({"value": [2., 2.5, 3.], "event_time": pd.date_range("2020-01-01", periods=3, tz="UTC"),
                      "available_time": pd.date_range("2020-01-01", periods=3, tz="UTC")})
    value, _ = factor_at(f, utc("2020-01-03T12:00Z"), {"kind": kind, "lookback": 2})
    assert value == pytest.approx(expected)


def test_preprocessing_training_only():
    m = ReturnModel("ridge").fit([[1], [2], [3]], [0, 1, 2])
    assert m.mean_[0] == 2
    m.predict([[1e9]])
    assert m.mean_[0] == 2


def test_ols_known_linear_solution():
    m = ReturnModel("ols").fit([[0], [1], [2], [3]], [1, 3, 5, 7])
    assert m.predict([[4]])[0] == pytest.approx(9)


def test_metrics_known_values():
    m = accuracy([100, 200], [110, 180])
    assert m["mape"] == 10
    assert m["mae"] == 15
    assert m["rmse"] == pytest.approx(np.sqrt(250))
    assert m["mean_signed_error"] == -5


@pytest.mark.parametrize("actual", [[0], [-1], [float("nan")]])
def test_invalid_percentage_metric(actual):
    with pytest.raises(ValueError):
        accuracy(actual, [1])


@pytest.mark.parametrize("change", ["hash", "units", "manifest", "protected", "unauthorised"])
def test_independent_data_guards(cfg, change):
    s = cfg["datasets"]["price"]
    if change == "hash": s["sha256"] = "0" * 64
    elif change == "units": s["unit"] = "USD"
    elif change == "manifest": s["manifest_sha256"] = "0" * 64
    elif change == "protected": s["csv"] = "validation/DO_NOT_OPEN.csv"
    else: cfg["access"]["authorised"] = False
    with pytest.raises(ValueError): loaded(cfg)


def test_range_rejected_before_csv_open(cfg):
    cfg["access"]["end"] = "2018-01-01"
    cfg["datasets"]["price"]["csv"] = "NONEXISTENT.csv"
    with pytest.raises(ValueError, match="CSV remains unopened"):
        loaded(cfg)


@pytest.mark.parametrize("problem", ["missing", "early", "naive", "duplicate", "unordered"])
def test_timestamp_and_schema_guards(cfg, problem):
    path = cfg["datasets"]["price"]["csv"]
    f = pd.read_csv(path)
    if problem == "missing": f["available_at"] = ""
    elif problem == "early": f.loc[0, "available_at"] = "2017-01-01T12:00:00Z"
    elif problem == "naive": f.loc[0, "available_at"] = "2017-01-01T21:00:00"
    elif problem == "duplicate": f.loc[1, "date"] = f.loc[0, "date"]
    else: f = f.iloc[::-1]
    f.to_csv(path, index=False)
    refresh(cfg)
    with pytest.raises(ValueError): loaded(cfg)


def test_exploratory_requires_disclosure(cfg):
    p = cfg["datasets"]["price"]["csv"]
    f = pd.read_csv(p)
    f["available_at"] = ""
    f.to_csv(p, index=False)
    refresh(cfg)
    cfg["timing"] = "exploratory"
    with pytest.raises(ValueError): loaded(cfg)
    cfg["datasets"]["price"]["availability_assumption"] = "Assume close time; NOT point-in-time evidence"
    assert len(loaded(cfg)["price"]) == len(f)


def test_immutability_and_reproduction(cfg, tmp_path):
    path = tmp_path / "config.json"
    write_json(path, cfg)
    output = run_experiment(path, tmp_path / "runs")
    assert verify_bundle(output)["verified_files"] > 8
    assert reproduce(output)["reproduced"]
    with pytest.raises(FileExistsError): run_experiment(path, tmp_path / "runs")
    assert compare([output, output])[str(output)]["common_origins"] > 10
    (output / "predictions.csv").write_text("tampered")
    with pytest.raises(ValueError, match="integrity"): verify_bundle(output)


@pytest.mark.parametrize("key,value", [("contributor", ""), ("author", ""), ("status", "group_approved")])
def test_attribution_and_model_approval(cfg, key, value):
    cfg[key] = value
    with pytest.raises(ValueError): validate_config(cfg)


def test_library_review_enforcement(tmp_path):
    root = tmp_path / "library"
    proposal = tmp_path / "method.json"
    write_json(proposal, {"id": "NEW001", "name": "Proposed method", "why_needed": "Gap",
        "references": ["REF-001"], "limitations": ["Unreviewed"], "proposed_changes": "New card"})
    pending = propose(proposal, root)
    with pytest.raises(ValueError): require_methods(["NEW001"], root)
    with pytest.raises(ValueError): approve(pending, "Jimmy", digest(pending), False, root)
    with pytest.raises(ValueError): approve(pending, "Jimmy", "wrong", True, root)
    approve(pending, "Jimmy", digest(pending), True, root)
    assert require_methods(["NEW001"], root)[0]["review"]["status"] == "human_approved"
    assert pending.exists()


def test_market_calendar_dst_and_holiday():
    market = {"calendar": "XNYS"}
    assert close_time("2019-03-08", market).hour == 21
    assert close_time("2019-03-15", market).hour == 20
    with pytest.raises(ValueError): close_time("2019-04-19", market)


def test_cli_discloses_unimplemented(capsys):
    assert main(["plan", "Compare ARIMA and Ridge for momentum"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert "arima" in output["requested_unimplemented"]
    assert main(["models"]) == 0
    assert "xgboost" not in json.loads(capsys.readouterr().out)["implemented"]


def test_initial_reference_catalogue():
    catalogue = json.loads((DEFAULT_LIBRARY / "catalogue.json").read_text(encoding="utf-8"))
    assert len(catalogue["references"]) == 18
    assert len({x["id"] for x in catalogue["references"]}) == 18
    assert all(x["human_review"] == "pending" for x in catalogue["references"])


def test_missing_calendar_row_cannot_extend_five_day_momentum(cfg):
    frames = loaded(cfg)
    frame = frames["price"].iloc[0:12].drop(index=9)
    with pytest.raises(ValueError, match="calendar"):
        factor_at(frame, utc("2017-01-12T23:00Z"), {"kind": "momentum", "lookback": 5})


def test_volatility_and_ma_gap():
    f = pd.DataFrame({"value": [1., 2., 4.], "event_time": pd.date_range("2020-01-01", periods=3, tz="UTC"),
                      "available_time": pd.date_range("2020-01-01", periods=3, tz="UTC")})
    vol, _ = factor_at(f, utc("2020-01-03T12:00Z"), {"kind": "volatility", "lookback": 2})
    gap, _ = factor_at(f, utc("2020-01-03T12:00Z"), {"kind": "moving_average_gap", "lookback": 2})
    assert vol == pytest.approx(0)
    assert gap == pytest.approx(4 / 3 - 1)


def test_changed_initial_card_needs_review(tmp_path):
    import shutil
    root = tmp_path / "library"
    shutil.copytree(DEFAULT_LIBRARY, root)
    path = root / "cards" / "M001.json"
    card = json.loads(path.read_text())
    card["name"] = "Unreviewed change"
    write_json(path, card)
    with pytest.raises(ValueError, match="pending human review"):
        require_methods(["M001"], root)


def test_failed_runs_preserve_configuration_and_reason(cfg, tmp_path):
    from src.agent2.records import index_experiments
    cfg["access"]["authorised"] = False
    path = tmp_path / "config.json"
    write_json(path, cfg)
    with pytest.raises(ValueError):
        run_experiment(path, tmp_path / "runs")
    row = index_experiments(tmp_path / "runs")[0]
    assert row["status"] == "failed"
    status = json.loads((Path(row["path"]) / "status.json").read_text())
    assert "authorised training" in status["reason"]


def test_method_hashes_survive_git_line_endings(tmp_path):
    import shutil
    root = tmp_path / "library"
    shutil.copytree(DEFAULT_LIBRARY, root)
    for p in (root / "cards").glob("*.json"):
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
    assert require_methods(["M001", "M003", "V001"], root)
