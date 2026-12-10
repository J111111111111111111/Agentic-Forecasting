import time
from datetime import date, timedelta
from .base import FetchRequest, ProviderError, ProviderResult


class YahooProvider:
    def fetch(self, request: FetchRequest) -> ProviderResult:
        import yfinance as yf
        if request.vintage:
            raise ProviderError("Yahoo does not provide historical vintages.")
        for attempt in range(3):
            try:
                ticker = yf.Ticker(request.identifier)
                frame = ticker.history(start=request.start,
                    end=(date.fromisoformat(request.end) + timedelta(days=1)).isoformat(),
                    interval="1d", auto_adjust=False, back_adjust=False, repair=False,
                    actions=True, keepna=True, timeout=30)
                if frame.empty:
                    raise ProviderError("Yahoo returned no observations.")
                raw = frame.to_csv().encode()
                frame = frame.reset_index()
                frame["date"] = frame.pop("Date").dt.strftime("%Y-%m-%d")
                return ProviderResult(frame, raw, {
                    "source_url": "https://finance.yahoo.com/quote/" + request.identifier + "/history/",
                    "publication_timestamp": None, "vintage": None,
                    "market_metadata": dict(getattr(ticker, "history_metadata", {}) or {}),
                    "warnings": ["Yahoo is unofficial; completeness and historical availability are unverified.",
                                 "Raw snapshot is yfinance output, not the original HTTP response.",
                                 "Unadjusted OHLC retained; Adj Close can be revised for corporate actions."]})
            except Exception:
                if attempt == 2:
                    raise ProviderError("Yahoo retrieval failed after 3 attempts; check symbol, dates, network or rate limits.") from None
                time.sleep(2 ** attempt)
