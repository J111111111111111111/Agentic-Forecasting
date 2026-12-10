import json
import re
from pathlib import Path


def safe_id(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Dataset IDs must contain only letters, numbers, underscores or hyphens.")
    return value


def load_registry(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for name, spec in data.items():
        safe_id(name)
        for key in ("provider", "frequency", "unit", "field"):
            if key not in spec:
                raise ValueError(f"{name}: missing registry field {key}")
        if not (spec.get("symbol") or spec.get("series_id") or spec.get("identifier")):
            raise ValueError(f"{name}: missing provider identifier")
    return data
