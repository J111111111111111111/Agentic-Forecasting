import json
import os
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .base import FetchRequest, ProviderError, ProviderResult


class FredProvider:
    endpoint = "https://api.stlouisfed.org/fred"

    def __init__(self, session=None):
        self.session = session or requests.Session()
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504],
                      allowed_methods=["GET"], respect_retry_after_header=True)
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def fetch(self, request: FetchRequest) -> ProviderResult:
        key = os.environ.get("FRED_API_KEY")
        if not key:
            raise ProviderError("Set FRED_API_KEY to use the official FRED API.")
        params = {"api_key": key, "file_type": "json", "series_id": request.identifier}
        if request.vintage:
            params.update(realtime_start=request.vintage, realtime_end=request.vintage)

        def get(path, extra):
            try:
                response = self.session.get(self.endpoint + path, params={**params, **extra}, timeout=(10, 30))
                response.raise_for_status()
                return response.json()
            except (requests.RequestException, ValueError):
                # Requests exceptions may contain the credential-bearing URL.
                raise ProviderError("FRED request failed; check series, key, network and rate limits.") from None

        meta = get("/series", {})["seriess"][0]
        rows, pages = [], []
        while True:
            page = get("/series/observations", {"observation_start": request.start,
                       "observation_end": request.end, "offset": len(rows), "limit": 100000})
            pages.append(page)
            batch = page["observations"]
            rows.extend(batch)
            if len(rows) >= int(page["count"]):
                break
            if not batch:
                raise ProviderError("FRED returned an incomplete paginated response.")
        return ProviderResult(pd.DataFrame(rows), json.dumps({"series": meta, "pages": pages}).encode(), {
            "source_url": self.endpoint + "/series/observations", "unit": meta.get("units"),
            "frequency": meta.get("frequency_short"), "series_metadata": meta,
            "vintage": request.vintage, "publication_timestamp": None,
            "warnings": ["FRED real-time dates have day precision, not verified intraday publication times.",
                         "Current history can contain revisions; specify --vintage for historical research."]})
