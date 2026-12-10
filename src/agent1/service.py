from datetime import date
import logging
from .providers import PROVIDERS
from .providers.base import FetchRequest
from .standardise import standardise
from .validation import validate, cutoff_filter
from .provenance import manifest
from .storage import Storage, merge_update


def retrieve(root, name, spec, start, end, cutoff=None, vintage=None, update=False, provider=None):
    if date.fromisoformat(start) > date.fromisoformat(end):
        raise ValueError("Start must not follow end.")
    if vintage:
        date.fromisoformat(vintage)
    if cutoff:
        import pandas as pd
        t = pd.Timestamp(cutoff)
        if t.tzinfo is None:
            raise ValueError("Cutoff requires timezone.")
        if vintage and pd.Timestamp(vintage, tz="UTC") > t:
            raise ValueError("Vintage must not follow the information cutoff.")
    request = FetchRequest(spec.get("symbol") or spec.get("series_id") or spec["identifier"], start, end, vintage,
                           tuple(spec.get("fields", [spec["field"]])))
    if spec["provider"] == "lseg" and spec["frequency"] != "daily":
        raise ValueError("The LSEG adapter currently supports daily pricing history only.")
    logging.getLogger("agent1").info("request provider=%s identifier=%s start=%s end=%s vintage=%s cutoff=%s",
        spec["provider"], request.identifier, start, end, vintage, cutoff)
    if provider is None:
        if spec["provider"] not in PROVIDERS:
            raise ValueError("Provider is not approved/registered.")
        provider = PROVIDERS[spec["provider"]]()
    result = provider.fetch(request)
    frame, info = standardise(result.observations, name, spec)
    quality = validate(frame, spec, start, end, result.metadata)
    quality["issues"]["invalid_values"] = info["invalid_values"]
    quality["requires_review"] |= bool(info["invalid_values"])
    store = Storage(root)
    update_info = None
    parent = None
    if update:
        old, previous = store.latest(name)
        if previous["spec"] != spec or previous["request"].get("vintage") != vintage or previous["cutoff"]["cutoff"] != cutoff_filter(frame, cutoff)[1]["cutoff"]:
            raise ValueError("Update must retain dataset specification, vintage and cutoff.")
        frame, update_info = merge_update(old, frame)
        parent = previous["run"]
    # Reapply cutoff to the entire merged dataset, never just incoming rows.
    frame, cutoff_report = cutoff_filter(frame, cutoff)
    quality["cutoff"] = cutoff_report
    quality["requires_review"] |= bool(cutoff_report["unknown"] or cutoff_report["excluded"])
    quality["scope"] = "Incoming provider response before cutoff; cutoff report covers merged output."
    frame = frame.sort_values("date", kind="stable").reset_index(drop=True)
    meta = manifest(name, spec, request, frame, result.raw, result.metadata, quality, cutoff_report, info["transformations"])
    meta.update(update=update_info, parent_run=parent)
    return store.save(name, frame, result.raw, meta, quality)
