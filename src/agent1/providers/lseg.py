"""Optional LSEG Workspace desktop adapter for daily pricing history."""
from datetime import date, timedelta
import importlib
import json
import os
import time
import pandas as pd
from .base import FetchRequest, ProviderError, ProviderResult


class LsegProvider:
    def __init__(self, library=None, sleep=time.sleep):
        self.library = library
        self.sleep = sleep

    def fetch(self, request: FetchRequest) -> ProviderResult:
        if request.vintage:
            raise ProviderError("LSEG pricing history adapter does not support as-of vintages.")
        fields = list(request.fields or ("TRDPRC_1",))
        if any(field.upper().startswith("TR.") for field in fields):
            raise ProviderError("This adapter supports pricing fields only; TR fundamentals/estimates require a separate schema and availability policy.")
        key = os.getenv("LSEG_APP_KEY")
        if not key:
            raise ProviderError("Set LSEG_APP_KEY and sign in to Workspace on this computer with entitled university access.")
        try:
            ld = self.library or importlib.import_module("lseg.data")
        except ImportError:
            raise ProviderError('Install the optional library: python -m pip install -e ".[lseg]"') from None
        frames, snapshots = [], []
        start, end = date.fromisoformat(request.start), date.fromisoformat(request.end)
        stage = "session setup"
        try:
            config = ld.get_config()
            config.set_param("http.request-timeout", 30)
            # Never enable credential-bearing SDK debug logs.
            config.set_param("logs.transports.console.enabled", False)
            config.set_param("logs.transports.file.enabled", False)
            session = ld.open_session(name="desktop.workspace", app_key=key)
            state = getattr(session.open_state, "value", session.open_state)
            if state != "Opened":
                raise ProviderError("LSEG Workspace session did not open. Check desktop sign-in, application key and API entitlement.")
            stage = "history retrieval"
            while start <= end:
                chunk_end = min(start + timedelta(days=365), end)
                if snapshots:
                    self.sleep(1)  # Sequential paced calls; do not flood a shared desktop session.
                frame = self._history(ld, request.identifier, fields, start, chunk_end)
                if not isinstance(frame, pd.DataFrame):
                    raise ProviderError("LSEG returned an unexpected response type.")
                snapshots.append({"start": str(start), "end": str(chunk_end), "rows": len(frame), "csv": frame.to_csv()})
                if not frame.empty:
                    if not isinstance(frame.index, pd.DatetimeIndex) or isinstance(frame.columns, pd.MultiIndex):
                        raise ProviderError("LSEG returned an unsupported date/column layout; inspect the instrument and fields.")
                    if any(field not in frame.columns for field in fields):
                        raise ProviderError("LSEG omitted requested pricing fields; check fields and entitlements.")
                    frame = frame.copy()
                    frame.insert(0, "date", frame.index.strftime("%Y-%m-%d"))
                    frames.append(frame.reset_index(drop=True))
                start = chunk_end + timedelta(days=1)
            if not frames:
                raise ProviderError("LSEG returned no history; check RIC, dates and data entitlements.")
            observations = pd.concat(frames, ignore_index=True)
            if observations[fields].isna().all().all():
                raise ProviderError("LSEG returned only missing values; data access has not been verified.")
            return ProviderResult(observations, json.dumps(snapshots).encode(), {
                "source_url": "https://developers.lseg.com/en/api-catalog/lseg-data-platform/lseg-data-library-for-python",
                "source_method": "lseg.data.get_history", "session": "desktop.workspace",
                "frequency": "D", "unit": None, "fields": fields, "adjustments": "unadjusted",
                "publication_timestamp": None, "vintage": None,
                "chunks": [{"start": row["start"], "end": row["end"], "rows": row["rows"]} for row in snapshots],
                "warnings": ["Licensed LSEG data; redistribution is subject to your university agreement.",
                             "Raw snapshot preserves SDK-returned CSV chunks, not original HTTP responses.",
                             "Units come from the registry and require instrument-level confirmation.",
                             "Daily pricing history is not a historical vintage; publication times remain unknown."]})
        except ProviderError:
            raise
        except Exception as exc:
            # SDK errors can contain keys, endpoints or account details.
            # Classify known errors without echoing their potentially sensitive text.
            detail = str(exc).lower()
            if "usernotpermission" in detail or "does not have permission for this universe" in detail:
                raise ProviderError("LSEG denied access to the requested instrument/history (data entitlement). "
                    "Ask your university Workspace administrator or LSEG support to confirm historical-pricing "
                    "API entitlement for the registered RIC. The agent will not substitute another instrument.") from None
            raise ProviderError(f"LSEG failed during {stage}. Check Workspace sign-in, key, RIC/field entitlements, connectivity and rate limits.") from None
        finally:
            try:
                ld.close_session()
            except Exception:
                pass

    def _history(self, ld, identifier, fields, start, end):
        # Retry only transport failures. Authentication, entitlement and rate-limit
        # errors stop immediately rather than repeated requests against restrictions.
        import httpx
        for attempt in range(3):
            try:
                return ld.get_history(universe=identifier, fields=fields, interval="daily",
                    start=str(start), end=str(end), count=10000, adjustments="unadjusted",
                    header_type=ld.HeaderType.NAME)
            except (httpx.TimeoutException, httpx.NetworkError):
                if attempt == 2:
                    raise
                self.sleep(2 ** attempt)
