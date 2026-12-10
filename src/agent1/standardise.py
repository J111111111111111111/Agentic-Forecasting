import pandas as pd


def standardise(frame, dataset_id, spec):
    frame = frame.copy()
    if frame.empty or "date" not in frame:
        raise ValueError("Provider returned no dated observations.")
    frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.strftime("%Y-%m-%d")
    field = spec["field"]
    if field not in frame:
        raise ValueError(f"Requested field {field} is absent from provider response.")
    invalid = []
    for col in set([field, "value", "Open", "High", "Low", "Close", "Adj Close", "Volume", *spec.get("fields", [])]) & set(frame):
        original = frame[col]
        numeric = pd.to_numeric(original, errors="coerce")
        invalid.extend(frame.loc[numeric.isna() & original.notna() & ~original.astype(str).isin([".", "", "nan"]), "date"].tolist())
        frame[col] = numeric
    frame["value"] = frame[field]
    frame["dataset_id"], frame["source"], frame["unit"] = dataset_id, spec["provider"], spec["unit"]
    if "available_at" not in frame:
        frame["available_at"] = ""
    return frame, {"invalid_values": sorted(set(invalid)), "transformations": [
        "Dates normalised to YYYY-MM-DD; numeric missing values stored as empty CSV cells.",
        f"value selects {field}; source OHLC fields retained; no imputation."]}
