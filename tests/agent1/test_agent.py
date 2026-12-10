import json
import os
from unittest.mock import Mock
import pandas as pd
import pytest
from src.agent1.providers.base import FetchRequest, ProviderResult, ProviderError
from src.agent1.providers.fred import FredProvider
from src.agent1.providers.yahoo import YahooProvider
from src.agent1.registry import load_registry, safe_id
from src.agent1.standardise import standardise
from src.agent1.validation import validate, cutoff_filter
from src.agent1.service import retrieve
from src.agent1.storage import Storage, merge_update
from src.agent1.provenance import checksum
from src.agent1.cli import main

SPEC = {"provider":"fred", "series_id":"DGS10", "frequency":"daily", "unit":"Percent", "field":"value"}


def result(values=("4.1", ".", "4.2")):
    return ProviderResult(pd.DataFrame({"date":["2026-10-19", "2026-10-20", "2026-10-21"], "value": values}),
                          b'{"fixture":true}', {"unit":"Percent", "frequency":"D", "publication_timestamp":None})


def test_standardisation_and_quality():
    raw = result(("4.1", ".", "bad"))
    frame, info = standardise(raw.observations, "yield", SPEC)
    assert frame.value.isna().sum() == 2
    assert info["invalid_values"] == ["2026-10-21"]
    frame = pd.concat([frame.iloc[::-1], frame.iloc[:1]])
    quality = validate(frame, SPEC, "2026-10-20", "2026-10-21")
    assert quality["issues"]["duplicates"]
    assert quality["issues"]["incorrect_order"]
    assert quality["issues"]["outside_range"]


def test_cutoff_does_not_invent_availability():
    frame, _ = standardise(result().observations, "yield", SPEC)
    frame["available_at"] = ["2026-10-20T10:00:00Z", "", "2026-10-22T10:00:00Z"]
    filtered, report = cutoff_filter(frame, "2026-10-21T12:00:00Z")
    assert len(filtered) == 2 and report["unknown"] == 1
    assert not report["verified_point_in_time"]
    with pytest.raises(ValueError):
        cutoff_filter(frame, "2026-10-21")


def test_yahoo_same_day_bar_excluded():
    frame, _ = standardise(result().observations, "yield", SPEC)
    frame["source"] = "yahoo"
    kept, report = cutoff_filter(frame, "2026-10-21T12:00:00Z")
    assert "2026-10-21" not in kept.date.tolist()
    assert not report["verified_point_in_time"]


def test_exchange_holidays():
    spec = {**SPEC, "calendar":"XNYS"}
    frame, _ = standardise(pd.DataFrame({"date":["2025-12-24", "2025-12-26"], "value":[1, 1]}), "test", spec)
    report = validate(frame, spec, "2025-12-24", "2025-12-26")
    assert report["issues"]["unexpected_gaps"] == []
    frame, _ = standardise(pd.DataFrame({"date":["2016-01-01", "2016-01-04"], "value":[None, 1]}), "test", spec)
    report = validate(frame, spec, "2016-01-01", "2016-01-04")
    assert report["calendar"]["verified"]
    assert report["calendar"]["missing_on_non_session_days"] == ["2016-01-01"]
    assert not report["issues"]["missing_values"]


def test_storage_manifest_update_freeze(tmp_path):
    provider = Mock()
    provider.fetch.return_value = result()
    folder = retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21", provider=provider)
    meta = json.loads((folder / "manifest.json").read_text())
    assert meta["raw_sha256"] == checksum(result().raw)
    assert meta["csv_sha256"] == checksum((folder / "data.csv").read_bytes())
    assert meta["publication_timestamp"] is None
    store = Storage(tmp_path)
    frozen = store.freeze("yield", "submission")
    frozen_bytes = (frozen / "data.csv").read_bytes()
    provider.fetch.return_value = result(("4.5", ".", "4.2"))
    retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21", update=True, provider=provider)
    frame, meta = store.latest("yield")
    assert frame.value.iloc[0] == 4.5
    assert len(meta["update"]["revisions"]) == 1
    assert (frozen / "data.csv").read_bytes() == frozen_bytes
    with pytest.raises(FileExistsError):
        store.freeze("yield", "submission")


def test_float_csv_roundtrip_does_not_create_revisions(tmp_path):
    provider = Mock(fetch=Mock(return_value=result((20.139999389648438, 22.899999618530273, 4.2))))
    retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21", provider=provider)
    retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21", update=True, provider=provider)
    assert Storage(tmp_path).latest("yield")[1]["update"]["revisions"] == []


def test_merge_added_overlap_and_duplicates():
    old, _ = standardise(result().observations, "yield", SPEC)
    new = old.iloc[-1:].copy()
    new["date"] = "2026-10-22"
    merged, report = merge_update(old, new)
    assert len(merged) == 4 and report["added"] == ["2026-10-22"]
    with pytest.raises(ValueError):
        merge_update(pd.concat([old, old]), new)


def test_fred_credentials(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="FRED_API_KEY"):
        FredProvider().fetch(FetchRequest("DGS10", "2020-01-01", "2020-01-02"))


def test_fred_pagination_vintage_and_interface(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "test-secret")
    session = Mock()
    bodies = [{"seriess":[{"units":"Percent", "frequency_short":"D"}]},
              {"count":2, "observations":[{"date":"2020-01-01", "value":"."}]},
              {"count":2, "observations":[{"date":"2020-01-02", "value":"1.2"}]}]
    session.get.side_effect = [Mock(json=Mock(return_value=body)) for body in bodies]
    data = FredProvider(session).fetch(FetchRequest("DGS10", "2020-01-01", "2020-01-02", "2020-02-01"))
    assert isinstance(data, ProviderResult) and len(data.observations) == 2
    assert session.get.call_args.kwargs["params"]["offset"] == 1
    assert session.get.call_args.kwargs["params"]["realtime_start"] == "2020-02-01"
    assert b"test-secret" not in data.raw


def test_fred_error_redacts_key(monkeypatch):
    import requests
    monkeypatch.setenv("FRED_API_KEY", "test-secret")
    session = Mock()
    session.get.side_effect = requests.ConnectionError("https://example/?api_key=test-secret")
    with pytest.raises(ProviderError) as error:
        FredProvider(session).fetch(FetchRequest("DGS10", "2020-01-01", "2020-01-02"))
    assert "test-secret" not in str(error.value)


def test_yahoo_adapter(monkeypatch):
    import yfinance as yf
    history = pd.DataFrame({"Close":[100], "Open":[99]}, index=pd.DatetimeIndex(["2020-01-02"], name="Date", tz="America/New_York"))
    ticker = Mock(history=Mock(return_value=history), history_metadata={"currency":"USD"})
    monkeypatch.setattr(yf, "Ticker", Mock(return_value=ticker))
    data = YahooProvider().fetch(FetchRequest("^GSPC", "2020-01-01", "2020-01-02"))
    assert isinstance(data, ProviderResult)
    assert ticker.history.call_args.kwargs["end"] == "2020-01-03"
    assert ticker.history.call_args.kwargs["auto_adjust"] is False


def test_yahoo_failure_is_bounded(monkeypatch):
    import yfinance as yf
    ticker = Mock(history=Mock(side_effect=RuntimeError("network failed")))
    monkeypatch.setattr(yf, "Ticker", Mock(return_value=ticker))
    monkeypatch.setattr("src.agent1.providers.yahoo.time.sleep", Mock())
    with pytest.raises(ProviderError, match="3 attempts"):
        YahooProvider().fetch(FetchRequest("^GSPC", "2020-01-01", "2020-01-02"))
    assert ticker.history.call_count == 3


def test_cli(tmp_path, capsys, monkeypatch):
    registry = tmp_path / "registry.json"
    registry.write_text(json.dumps({"yield":SPEC}))
    prefix = ["--root", str(tmp_path), "--registry", str(registry)]
    assert main(prefix + ["list"]) == 0
    assert "yield" in capsys.readouterr().out
    monkeypatch.setattr("src.agent1.service.PROVIDERS", {"fred":lambda: Mock(fetch=Mock(return_value=result()))})
    assert main(prefix + ["fetch", "yield", "--start", "2026-10-19", "--end", "2026-10-21"]) == 0
    assert main(prefix + ["validate", "yield"]) == 0
    assert main(prefix + ["metadata", "yield"]) == 0
    assert main(prefix + ["fetch", "missing", "--start", "2020-01-01"]) == 1


def test_paths_and_invalid_range(tmp_path):
    with pytest.raises(ValueError):
        safe_id("../outside")
    with pytest.raises(ValueError):
        retrieve(tmp_path, "yield", SPEC, "2020-02-01", "2020-01-01")


def test_update_rejects_changed_cutoff(tmp_path):
    provider = Mock(fetch=Mock(return_value=result()))
    retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21", provider=provider)
    with pytest.raises(ValueError, match="retain"):
        retrieve(tmp_path, "yield", SPEC, "2026-10-19", "2026-10-21",
                 cutoff="2026-10-21T12:00:00Z", update=True, provider=provider)


def test_empty_output_and_all_known_availability():
    frame, _ = standardise(result().observations, "yield", SPEC)
    empty, report = cutoff_filter(frame, "2020-01-01T12:00:00Z")
    assert empty.empty and not report["verified_point_in_time"]
    assert validate(empty, SPEC)["requires_review"]
    frame["available_at"] = "2026-10-22T00:00:00Z"
    _, report = cutoff_filter(frame, "2026-10-23T00:00:00Z")
    assert report["verified_point_in_time"]


def test_frequency_units_nonfinite():
    frame, _ = standardise(result(("1", "inf", "2")).observations, "yield", SPEC)
    report = validate(frame, SPEC, metadata={"unit":"USD", "frequency":"M"})
    assert report["issues"]["unit_inconsistency"]
    assert report["issues"]["frequency_mismatch"]
    assert report["issues"]["nonfinite_values"]


@pytest.mark.integration
@pytest.mark.skipif(os.getenv("AGENT1_LIVE") != "1", reason="Set AGENT1_LIVE=1 for live network requests")
@pytest.mark.parametrize("name", ["sp500_price", "vix", "us_10y_yield"])
def test_live(tmp_path, name):
    if name == "us_10y_yield" and not os.getenv("FRED_API_KEY"):
        pytest.skip("FRED_API_KEY missing")
    spec = load_registry("config/datasets.json")[name]
    path = retrieve(tmp_path, name, spec, "2025-01-02", "2025-01-10")
    assert len(pd.read_csv(path / "data.csv")) > 0
