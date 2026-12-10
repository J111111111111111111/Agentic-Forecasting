"""Synthetic checks for the separate retrospective reconstruction path."""
import pandas as pd
import pytest

from src.contributors.jimmy import jimmy_sp500_reconstruct_missed_run as missed


def test_reject_future_source_before_calculations(monkeypatch):
    monkeypatch.setattr(missed.scheduled, "prepare_frame", lambda *a: pytest.fail("Future rows reached calculations"))
    raw = pd.DataFrame({"date": ["2026-11-05", "2026-11-06"]})
    with pytest.raises(ValueError, match="no later rows"):
        missed.reconstruct(raw, "2026-11-05T22:15:00Z")


def test_requires_timezone():
    with pytest.raises(ValueError, match="UTC"):
        missed.reconstruct(pd.DataFrame(), "2026-11-05T22:15:00")


def test_arithmetic_targets_and_historical_cutoff(monkeypatch):
    frame = pd.DataFrame({"date": ["2026-11-05"], "value": [100.0], "momentum": [.05],
                          "available_time": [pd.Timestamp("2026-11-05T22:00:00Z")]})
    cal = missed.scheduled.calendar("2026-11-01", "2026-12-01")
    monkeypatch.setattr(missed.scheduled, "prepare_frame", lambda raw: (frame, cal))
    monkeypatch.setattr(missed.scheduled, "examples", lambda *a: [])
    calls = []
    def states(examples, cutoff):
        calls.append(cutoff)
        return {"states": {name: {"intercept": .01, "mean": [0.0], "scale": [1.0],
                                   "coefficients": [.2]} for name in missed.scheduled.MODELS},
                "latest_label_available": "2026-11-05T22:00:00Z"}
    monkeypatch.setattr(missed.scheduled, "fit_states", states)
    forecasts, _ = missed.reconstruct(frame, "2026-11-05T22:15:00Z")
    assert len(forecasts) == 12 and all(f["retrospective"] for f in forecasts)
    assert all(f["prediction"] == pytest.approx(102.0) for f in forecasts)
    assert {f["target_date"] for f in forecasts} == {"2026-11-06", "2026-11-12"}
    assert calls == [pd.Timestamp("2026-11-05T22:15Z")] * 2
    with pytest.raises(ValueError, match="plus one hour"):
        missed.reconstruct(frame, "2026-11-05T21:15:00Z")
