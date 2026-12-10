import hashlib
from datetime import datetime, timezone
import importlib.metadata


def checksum(content):
    return hashlib.sha256(content).hexdigest()


def manifest(dataset_id, spec, request, frame, raw, metadata, quality, cutoff, transformations):
    versions = {}
    for package in ("pandas", "requests", "yfinance", "exchange-calendars", "lseg-data"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return {"dataset_id": dataset_id, "spec": spec, "request": vars(request),
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "observation_start": frame["date"].min() if len(frame) else None,
            "observation_end": frame["date"].max() if len(frame) else None,
            "last_observation": frame.iloc[-1].to_dict() if len(frame) else None,
            "publication_timestamp": None, "source": metadata, "cutoff": cutoff,
            "raw_sha256": checksum(raw), "quality": quality,
            "transformations": transformations, "dependency_versions": versions}
