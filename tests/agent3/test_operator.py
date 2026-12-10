"""Artificial fixtures only; never access any market training/validation/test data."""
import copy
import json
from pathlib import Path
import pandas as pd
import pytest
from src.agent2.data import digest
from src.agent2.models import ReturnModel
from src.agent3.demo import make_fixture
from src.agent3.operator import (read_json, write_json, spec_hash, calculate, resolve_request,
                                run, reproduce, verify, validate_spec, validate_approval)
from src.agent3.cli import main


@pytest.fixture
def case(tmp_path):
    path = make_fixture(tmp_path / "fixture")
    request = resolve_request(path)
    return path, read_json(request["spec"]), read_json(request["approval"]), request


def rewrite(path, value):
    Path(path).write_text(json.dumps(value, indent=2), encoding="utf-8")


def refresh(request):
    inp = request["inputs"]["price"]
    inp["csv_sha256"] = digest(inp["csv"])
    meta = read_json(inp["manifest"])
    meta["csv_sha256"] = inp["csv_sha256"]
    rewrite(inp["manifest"], meta)
    inp["manifest_sha256"] = digest(inp["manifest"])


def test_known_solution_and_friday_noon_clock(case):
    _, s, a, r = case
    result = calculate(s, a, r)
    assert result["point_forecast"] == pytest.approx(113.3)
    assert result["unchanged_price_benchmark"] == 110
    assert result["expected_return"] == pytest.approx(.03)
    assert result["arithmetic_check_passed"]
    assert result["base_event_time"] == "2019-05-02 20:00:00+00:00"
    assert not result["human_submission_approved"]


def test_no_change_state(case):
    _, s, a, r = case
    s["state"].update(model="no_change", intercept=0, coefficients=[0])
    a["spec_sha256"] = spec_hash(s)
    result = calculate(s, a, r)
    assert result["point_forecast"] == result["unchanged_price_benchmark"]


def test_agent2_frozen_state_matches_operator(case):
    _, s, a, r = case
    model = ReturnModel("ridge", 1).fit([[.01], [.03], [-.01], [.02]], [.01, .005, -.005, .02])
    s["state"] = model.state()
    a["spec_sha256"] = spec_hash(s)
    result = calculate(s, a, r)
    expected = 110 * (1 + model.predict([[110 / 100 - 1]])[0])
    assert result["point_forecast"] == pytest.approx(expected)


@pytest.mark.parametrize("field", ["intercept", "coefficients"])
def test_model_tampering_invalidates_approval(case, field):
    _, s, a, r = case
    s["state"][field] = .5 if field == "intercept" else [.5]
    r["inputs"]["price"]["csv"] = "DO_NOT_OPEN.csv"
    with pytest.raises(ValueError, match="exact frozen"):
        calculate(s, a, r)


@pytest.mark.parametrize("key,value", [("refit_policy", "refit"), ("usage", "auto_promote")])
def test_unsupported_model_authority(case, key, value):
    _, s, _, _ = case
    s[key] = value
    with pytest.raises(ValueError): validate_spec(s)


@pytest.mark.parametrize("bad", ["negative_scale", "dimension", "nonfinite", "nochange_nonzero", "unsupported"])
def test_bad_frozen_state(case, bad):
    _, s, _, _ = case
    if bad == "negative_scale": s["state"]["scale"] = [-1]
    elif bad == "dimension": s["state"]["mean"] = []
    elif bad == "nonfinite": s["state"]["intercept"] = float("nan")
    elif bad == "nochange_nonzero": s["state"]["model"] = "no_change"
    else: s["state"]["model"] = "xgboost"
    with pytest.raises(ValueError): validate_spec(s)


@pytest.mark.parametrize("bad", ["target_time", "horizon", "cutoff_after_target", "mode", "no_access"])
def test_request_guards(case, bad):
    _, s, a, r = case
    if bad == "target_time": r["target"] = "2019-05-10T19:00:00Z"
    elif bad == "horizon": r["target"] = "2019-05-17T20:00:00Z"
    elif bad == "cutoff_after_target": r["cutoff"] = "2019-05-11T12:00:00Z"
    elif bad == "mode": r["mode"] = "approved_forecast"
    else: r["data_access_authorised"] = False
    with pytest.raises(ValueError): calculate(s, a, r)


@pytest.mark.parametrize("kind", ["manifest_hash", "csv_hash", "protected_path", "identifier", "unknown_evidence"])
def test_input_guards(case, kind):
    _, s, a, r = case
    inp = r["inputs"]["price"]
    if kind == "manifest_hash": inp["manifest_sha256"] = "0" * 64
    elif kind == "csv_hash": inp["csv_sha256"] = "0" * 64
    elif kind == "protected_path": inp["csv"] = "validation/DO_NOT_OPEN.csv"
    elif kind == "unknown_evidence": inp["revision_evidence"] = ""
    else:
        m = read_json(inp["manifest"])
        m["spec"]["identifier"] = "SPY"
        rewrite(inp["manifest"], m)
        inp["manifest_sha256"] = digest(inp["manifest"])
    with pytest.raises(ValueError): calculate(s, a, r)


def test_future_manifest_rejected_before_csv_open(case):
    _, s, a, r = case
    inp = r["inputs"]["price"]
    meta = read_json(inp["manifest"])
    meta["observation_end"] = "2019-05-03"
    rewrite(inp["manifest"], meta)
    inp["manifest_sha256"] = digest(inp["manifest"])
    inp["csv"] = "DO_NOT_OPEN.csv"
    with pytest.raises(ValueError, match="CSV not opened"):
        calculate(s, a, r)


@pytest.mark.parametrize("bad", ["unknown_time", "late_publication", "early_publication", "missing_value", "units", "duplicate", "gap"])
def test_row_checks(case, bad):
    _, s, a, r = case
    inp = r["inputs"]["price"]
    f = pd.read_csv(inp["csv"])
    if bad == "unknown_time": f.loc[0, "available_at"] = ""
    elif bad == "late_publication": f.loc[0, "available_at"] = "2019-05-03T13:00:00Z"
    elif bad == "early_publication": f.loc[0, "available_at"] = "2019-04-25T12:00:00Z"
    elif bad == "missing_value": f.loc[0, "value"] = None
    elif bad == "units": f.loc[0, "unit"] = "USD"
    elif bad == "duplicate": f.loc[1, "date"] = f.loc[0, "date"]
    else: f = f.drop(index=2)
    f.to_csv(inp["csv"], index=False)
    refresh(r)
    with pytest.raises(ValueError): calculate(s, a, r)


def test_production_needs_group_approval_before_input_access(case):
    _, s, a, r = case
    s["usage"], r["mode"] = "approved_forecast", "approved_forecast"
    s["market"]["target_definition"] = "official_price_index_close"
    s["datasets"]["price"]["provider"] = "yahoo"
    a["spec_sha256"] = spec_hash(s)
    r["inputs"]["price"]["csv"] = "DO_NOT_OPEN.csv"
    with pytest.raises(ValueError, match="group decision"):
        calculate(s, a, r)


def test_production_rejects_etf_substitution(case):
    _, s, _, _ = case
    s["usage"] = "approved_forecast"
    s["market"].update(name="SP500", target_definition="official_price_index_close")
    s["datasets"]["price"]["provider"] = "yahoo"
    s["datasets"]["price"]["identifier"] = "SPY"
    with pytest.raises(ValueError, match="ETF"):
        validate_spec(s)


def test_approval_date_guards(case):
    _, s, a, r = case
    a["approved_at"] = "2019-05-04T10:00:00Z"
    with pytest.raises(ValueError, match="Approval"):
        calculate(s, a, r)


def test_bundle_immutability_integrity_and_reproduction(case, tmp_path):
    path, _, _, _ = case
    folder = run(path, tmp_path / "runs")
    assert verify(folder)["verified_files"] >= 8
    assert reproduce(folder)["reproduced"]
    with pytest.raises(FileExistsError): run(path, tmp_path / "runs")
    (folder / "forecast.json").write_text("tampered")
    with pytest.raises(ValueError, match="integrity"):
        verify(folder)


def test_failed_run_is_preserved(case, tmp_path):
    path, _, _, _ = case
    r = read_json(path)
    r["data_access_authorised"] = False
    rewrite(path, r)
    with pytest.raises(ValueError): run(path, tmp_path / "runs")
    assert (tmp_path / "runs" / r["run_id"] / "failure.json").exists()


def test_cli_never_grants_approval(case, tmp_path, capsys):
    path, _, _, _ = case
    target = tmp_path / "pending.json"
    assert main(["approval-template", "--spec", str(path.parent / "model.json"), "--output", str(target)]) == 0
    assert read_json(target)["status"] == "pending"
    assert not read_json(target)["group_approval_attested"]


def test_canonical_spec_hash_and_duplicate_json_keys(case, tmp_path):
    _, s, _, _ = case
    assert spec_hash(s) == spec_hash(dict(reversed(list(s.items()))))
    path = tmp_path / "bad.json"
    path.write_text('{"x": 1, "x": 2}')
    with pytest.raises(ValueError, match="Duplicate"):
        read_json(path)


def test_no_fitting_during_execution(case, monkeypatch):
    _, s, a, r = case
    def forbidden(*args, **kwargs):
        raise AssertionError("Fitting forbidden in Agent 3")
    monkeypatch.setattr(ReturnModel, "fit", forbidden)
    assert calculate(s, a, r)["arithmetic_check_passed"]


def test_frozen_origin_rule(case):
    _, s, a, r = case
    r["cutoff"] = "2019-05-03T11:00:00Z"
    with pytest.raises(ValueError, match="origin convention"):
        calculate(s, a, r)


def test_no_production_forecast_before_cutoff(case):
    _, s, a, r = case
    s["usage"], r["mode"] = "approved_forecast", "approved_forecast"
    s["market"]["target_definition"] = "official_price_index_close"
    s["datasets"]["price"]["provider"] = "yahoo"
    with pytest.raises(ValueError, match="before its cutoff"):
        calculate(s, a, r, now="2019-05-02T10:00:00Z")


def test_submission_cutoff_guard(case):
    _, s, a, r = case
    s["usage"], r["mode"], r["purpose"] = "approved_forecast", "approved_forecast", "submission"
    s["market"]["target_definition"] = "official_price_index_close"
    s["datasets"]["price"]["provider"] = "yahoo"
    with pytest.raises(ValueError, match="coursework"):
        calculate(s, a, r)


def test_stale_input_refused(case):
    _, s, a, r = case
    s["datasets"]["price"]["max_staleness_days"] = .01
    a["spec_sha256"] = spec_hash(s)
    with pytest.raises(ValueError, match="stale"):
        calculate(s, a, r)


def test_two_factor_yield_change(case, tmp_path):
    _, s, a, r = case
    inp = r["inputs"]["price"]
    frame = pd.read_csv(inp["csv"])
    frame["value"] = [2, 2.1, 2.05, 2.2, 2.3, 2.4]
    frame["dataset_id"], frame["unit"] = "synthetic_yield", "Percent"
    csv, manifest = tmp_path / "yield.csv", tmp_path / "yield_manifest.json"
    frame.to_csv(csv, index=False)
    m = read_json(inp["manifest"])
    m.update(dataset_id="synthetic_yield", spec={"provider": "synthetic", "identifier": "SYNTHETIC_YIELD", "unit": "Percent"}, csv_sha256=digest(csv))
    write_json(manifest, m)
    s["datasets"]["yield"] = {"dataset_id": "synthetic_yield", "provider": "synthetic", "identifier": "SYNTHETIC_YIELD",
        "unit": "Percent", "calendar": "weekday", "observation_time_utc": "20:00:00", "max_staleness_days": 4}
    s["factors"].append({"name": "yield_change5", "kind": "yield_change", "dataset": "yield", "lookback": 5,
        "max_staleness_days": 4, "formula": "yield_last-yield_(last-5)", "unit": "percentage_points", "rationale": "Artificial known-outcome rate input"})
    s["state"].update(mean=[0, 0], scale=[1, 1], coefficients=[.2, -.1])
    r["inputs"]["yield"] = {"csv": str(csv), "manifest": str(manifest), "csv_sha256": digest(csv),
        "manifest_sha256": digest(manifest), "availability_evidence": "Artificial clock", "revision_evidence": "Immutable synthetic construction"}
    a["spec_sha256"] = spec_hash(s)
    assert calculate(s, a, r)["point_forecast"] == pytest.approx(108.9)


def test_pending_approval_cannot_execute(case):
    _, s, a, r = case
    s["usage"], r["mode"] = "approved_forecast", "approved_forecast"
    s["market"]["target_definition"] = "official_price_index_close"
    s["datasets"]["price"]["provider"] = "yahoo"
    a.update(status="pending", scope="frozen_model_execution", spec_sha256=spec_hash(s), approved_by=[], group_approval_attested=False)
    with pytest.raises(ValueError, match="group decision"):
        calculate(s, a, r)


def test_approved_path_with_artificial_provider_fixture(case):
    # All observations and approver identities here are fictional test fixtures.
    _, s, a, r = case
    s["usage"], r["mode"] = "approved_forecast", "approved_forecast"
    s["market"].update(name="SP500", target_definition="official_price_index_close")
    s["datasets"]["price"].update(provider="yahoo", identifier="^GSPC")
    a.update(status="group_approved", scope="frozen_model_execution", spec_sha256=spec_hash(s),
             group_approval_attested=True, approved_by=["Fictional test reviewer"],
             decision_reference="Artificial approval fixture; not an actual group decision")
    inp = r["inputs"]["price"]
    f = pd.read_csv(inp["csv"])
    f["source"] = "yahoo"
    f.to_csv(inp["csv"], index=False)
    m = read_json(inp["manifest"])
    m["spec"].update(provider="yahoo", identifier="^GSPC")
    rewrite(inp["manifest"], m)
    refresh(r)
    result = calculate(s, a, r)
    assert result["point_forecast"] == pytest.approx(113.3)
    assert result["status"] == "calculated_pending_human_submission_review"


def test_subsecond_cutoff_not_silently_rounded(case):
    _, s, a, r = case
    r["cutoff"] = "2019-05-03T12:00:00.000001Z"
    with pytest.raises(ValueError, match="origin convention"):
        calculate(s, a, r)


def test_daily_dates_do_not_silently_discard_intraday_time(case):
    from src.agent3.operator import event_time
    with pytest.raises(ValueError):
        event_time("2019-05-02T23:00:00Z", {"calendar": "XNYS"})
