"""Synthetic checks for search boundaries, precommitment and failure preservation."""
import json

import pytest

from test_agent2 import cfg  # shared synthetic fixture; never opens market data
from src.agent2 import data, records
from src.contributors.jimmy import jimmy_sp500_bounded_research as search


def prepared(cfg, tmp_path):
    config = tmp_path / "config.json"
    records.write_json(config, cfg)
    plan = {"max_experiments": 2,
            "folds": [{"start": "2017-08-01T00:00:00Z", "end": "2017-12-31T23:00:00Z"},
                      {"start": "2018-01-01T00:00:00Z", "end": "2018-12-14T12:00:00Z"}],
            "candidates": [{"id": f"ridge-{i}", "rationale": "Synthetic sensitivity check",
                            "model": {"name": "ridge", "alpha": alpha},
                            "training": {"kind": "expanding", "min_origins": 12}}
                           for i, alpha in enumerate((1.0, 10.0))]}
    plan_path = tmp_path / "search.json"
    records.write_json(plan_path, plan)
    protocol = tmp_path / "protocol.json"
    result = search.freeze(config, plan_path, protocol)
    return protocol, result["protocol_sha256"]


def test_end_to_end_and_reproduction(cfg, tmp_path):
    protocol, sha = prepared(cfg, tmp_path)
    out = tmp_path / "run"
    result = search.run(protocol, sha, out)
    assert result["status"] == "complete"
    assert result["attempted"] == 2
    assert search.verify(out)["verified"]
    again = search.run(protocol, sha, tmp_path / "reproduction")
    assert again == result
    for candidate in ("ridge-0", "ridge-1"):
        for i in (0, 1):
            name = f"{candidate}/fold-{i}-predictions.csv"
            assert (out / name).read_bytes() == (tmp_path / "reproduction" / name).read_bytes()
    with pytest.raises(FileExistsError):
        search.run(protocol, sha, out)
    (out / "summary.json").write_text("{}")
    with pytest.raises(ValueError, match="integrity"):
        search.verify(out)


def test_protocol_and_evaluator_tampering_refused(cfg, tmp_path, monkeypatch):
    protocol, sha = prepared(cfg, tmp_path)
    monkeypatch.setattr(search, "evaluator_hashes", lambda: {})
    with pytest.raises(ValueError, match="Evaluator"):
        search.run(protocol, sha, tmp_path / "refused")
    assert not (tmp_path / "refused").exists()
    protocol.write_text(protocol.read_text() + " ")
    with pytest.raises(ValueError, match="hash mismatch"):
        search.run(protocol, sha, tmp_path / "refused")


@pytest.mark.parametrize("change", ["partition", "overlap", "budget", "target", "duplicate", "window"])
def test_bad_boundaries_refused_before_loading(cfg, tmp_path, monkeypatch, change):
    protocol, _ = prepared(cfg, tmp_path)
    p = json.loads(protocol.read_text())
    if change == "partition": p["config"]["access"]["partition"] = "validation"
    if change == "overlap": p["folds"][1]["start"] = p["folds"][0]["end"]
    if change == "budget": p["max_experiments"] = 1
    if change == "target": p["config"]["origins"].append("2018-12-28T12:00:00Z")
    if change == "duplicate": p["candidates"][1]["id"] = p["candidates"][0]["id"]
    if change == "window": p["candidates"][0]["training"].update(kind="rolling", window_origins=2)
    monkeypatch.setattr(data, "load_snapshot", lambda *a: pytest.fail("Should refuse before snapshot loading"))
    with pytest.raises(ValueError): search.validate_protocol(p)


def test_failed_attempt_stays_in_ledger_and_suppresses_ranking(cfg, tmp_path):
    protocol, _ = prepared(cfg, tmp_path)
    p = json.loads(protocol.read_text())
    p["candidates"][1]["training"]["min_origins"] = 1000
    records.write_json(protocol, p)
    out = tmp_path / "failed-search"
    result = search.run(protocol, data.digest(protocol), out)
    assert result["status"] == "incomplete"
    assert result["training_mape_ranking"] == []
    events = [json.loads(line) for line in (out / "ledger.jsonl").read_text().splitlines()]
    assert [x["status"] for x in events] == ["complete", "failed"]
    assert (out / "ridge-1/started.json").exists()
    assert search.verify(out)["verified"]


def test_method_version_change_refused(cfg, tmp_path, monkeypatch):
    protocol, sha = prepared(cfg, tmp_path)
    monkeypatch.setattr(search.library, "require_methods", lambda *a: [])
    with pytest.raises(ValueError, match="method cards changed"):
        search.run(protocol, sha, tmp_path / "refused")
    assert not (tmp_path / "refused").exists()
