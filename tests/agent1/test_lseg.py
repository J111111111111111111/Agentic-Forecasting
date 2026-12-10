import inspect
from unittest.mock import Mock
import pandas as pd
import pytest
from src.agent1.providers.lseg import LsegProvider
from src.agent1.providers.base import FetchRequest, ProviderError
from src.agent1.service import retrieve
from src.agent1.storage import Storage
from src.agent1.registry import load_registry
from src.agent1.validation import cutoff_filter


def library():
    ld = Mock()
    ld.open_session.return_value.open_state = "Opened"
    ld.get_history.return_value = pd.DataFrame({"TRDPRC_1": [100.25], "OPEN_PRC": [100],
        "HIGH_1": [101], "LOW_1": [99]}, index=pd.DatetimeIndex(["2025-01-02"], name="Date"))
    return ld


def test_missing_credentials(monkeypatch):
    monkeypatch.delenv("LSEG_APP_KEY", raising=False)
    with pytest.raises(ProviderError, match="LSEG_APP_KEY"):
        LsegProvider().fetch(FetchRequest(".SPX", "2025-01-01", "2025-01-03"))


def test_lseg_end_to_end(tmp_path, monkeypatch):
    pytest.importorskip("httpx")
    monkeypatch.setenv("LSEG_APP_KEY", "test-app-key")
    ld = library()
    spec = load_registry("config/datasets.json")["sp500_price_lseg"]
    retrieve(tmp_path, "sp500_price_lseg", spec, "2025-01-01", "2025-01-03",
             provider=LsegProvider(ld, Mock()))
    frame, manifest = Storage(tmp_path).latest("sp500_price_lseg")
    assert frame.value.iloc[0] == 100.25
    assert manifest["source"]["adjustments"] == "unadjusted"
    assert "test-app-key" not in str(manifest)
    assert ld.get_history.call_args.kwargs["fields"] == spec["fields"]
    ld.close_session.assert_called_once()
    kept, report = cutoff_filter(frame, "2025-01-02T12:00:00Z")
    assert kept.empty and not report["verified_point_in_time"]


def test_chunking_and_current_sdk_signature(monkeypatch):
    real_ld = pytest.importorskip("lseg.data")
    monkeypatch.setenv("LSEG_APP_KEY", "test-app-key")
    ld = library()
    # Bind to the real installed signature, preventing outdated SDK arguments.
    signature = inspect.signature(real_ld.get_history)
    def history(**kwargs):
        signature.bind(**kwargs)
        return pd.DataFrame({"TRDPRC_1": [1]}, index=pd.DatetimeIndex([kwargs["start"]]))
    ld.get_history.side_effect = history
    sleeper = Mock()
    data = LsegProvider(ld, sleeper).fetch(FetchRequest(".SPX", "2020-01-01", "2021-01-05"))
    assert len(data.observations) == 2
    assert ld.get_history.call_args_list[0].kwargs["end"] == "2020-12-31"
    assert ld.get_history.call_args_list[1].kwargs["start"] == "2021-01-01"
    assert sleeper.call_count == 1


@pytest.mark.parametrize("kind", ["closed", "error", "empty", "nulls", "missing_field"])
def test_failures_close_and_redact(monkeypatch, kind):
    pytest.importorskip("httpx")
    monkeypatch.setenv("LSEG_APP_KEY", "secret-app-key")
    ld = library()
    if kind == "closed":
        ld.open_session.return_value.open_state = "Closed"
    elif kind == "error":
        ld.get_history.side_effect = RuntimeError("key=secret-app-key")
    elif kind == "empty":
        ld.get_history.return_value = pd.DataFrame()
    elif kind == "nulls":
        ld.get_history.return_value.loc[:, :] = float("nan")
    else:
        ld.get_history.return_value = ld.get_history.return_value.drop(columns="TRDPRC_1")
    with pytest.raises(ProviderError) as exc:
        LsegProvider(ld, Mock()).fetch(FetchRequest(".SPX", "2025-01-01", "2025-01-03"))
    assert "secret-app-key" not in str(exc.value)
    ld.close_session.assert_called_once()


def test_transport_retry_bounded(monkeypatch):
    httpx = pytest.importorskip("httpx")
    monkeypatch.setenv("LSEG_APP_KEY", "test-app-key")
    ld = library()
    ld.get_history.side_effect = httpx.ReadTimeout("private details")
    sleeper = Mock()
    with pytest.raises(ProviderError):
        LsegProvider(ld, sleeper).fetch(FetchRequest(".SPX", "2025-01-01", "2025-01-03"))
    assert ld.get_history.call_count == 3
    assert [call.args[0] for call in sleeper.call_args_list] == [1, 2]


def test_rejects_unsupported_requests():
    with pytest.raises(ProviderError, match="vintages"):
        LsegProvider().fetch(FetchRequest(".SPX", "2025-01-01", "2025-01-03", "2025-02-01"))
    with pytest.raises(ProviderError, match="pricing fields"):
        LsegProvider().fetch(FetchRequest(".SPX", "2025-01-01", "2025-01-03", fields=("TR.RevenueMean",)))


def test_entitlement_error_is_actionable_and_redacted(monkeypatch):
    pytest.importorskip("httpx")
    monkeypatch.setenv("LSEG_APP_KEY", "secret-app-key")
    ld = library()
    ld.get_history.side_effect = RuntimeError(
        "secret-app-key TS.Interday.UserNotPermission.70112, User does not have permission for this universe")
    with pytest.raises(ProviderError, match="data entitlement") as exc:
        LsegProvider(ld, Mock()).fetch(FetchRequest(".SPX", "2025-01-02", "2025-01-10"))
    assert "secret-app-key" not in str(exc.value)
    assert ld.get_history.call_count == 1
    ld.close_session.assert_called_once()
