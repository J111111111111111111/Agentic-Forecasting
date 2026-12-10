import json
import shutil
import uuid
import math
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
from .registry import safe_id
from .provenance import checksum


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, default=str, allow_nan=False), encoding="utf-8")


def clean_json(value):
    if isinstance(value, dict):
        return {str(k): clean_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean_json(v) for v in value]
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


class Storage:
    def __init__(self, root):
        self.root = Path(root)

    def latest(self, name):
        pointer = self.root / "data" / "processed" / safe_id(name) / "latest.json"
        if not pointer.exists():
            raise ValueError(f"No stored dataset: {name}")
        run = json.loads(pointer.read_text())["run"]
        folder = pointer.parent / run
        return pd.read_csv(folder / "data.csv", keep_default_na=True, float_precision="round_trip"), json.loads((folder / "manifest.json").read_text())

    def save(self, name, frame, raw, meta, quality):
        safe_id(name)
        run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:12]
        folder = self.root / "data" / "processed" / name / run
        folder.mkdir(parents=True, exist_ok=False)
        raw_path = self.root / "data" / "raw" / name / (run + ".raw")
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_bytes(raw)
        csv = frame.to_csv(index=False).encode()
        (folder / "data.csv").write_bytes(csv)
        meta.update(run=run, raw_path=str(raw_path.resolve()), csv_sha256=checksum(csv))
        write_json(folder / "manifest.json", clean_json(meta))
        write_json(folder / "quality.json", clean_json(quality))
        pointer = folder.parent / (run + ".tmp")
        write_json(pointer, {"run":run})
        pointer.replace(folder.parent / "latest.json")
        return folder.resolve()

    def freeze(self, name, label):
        safe_id(label)
        _, meta = self.latest(name)
        source = self.root / "data" / "processed" / name / meta["run"]
        destination = self.root / "data" / "frozen" / name / label
        # copytree fails on any existing snapshot; never overwrite.
        shutil.copytree(source, destination)
        return destination.resolve()


def merge_update(old, new):
    if old["date"].duplicated().any() or new["date"].duplicated().any():
        raise ValueError("Cannot update a dataset with duplicate dates; inspect its quality report.")
    a, b = old.set_index("date"), new.set_index("date")
    changes = []
    # Availability annotations are recomputed after merging.
    columns = sorted((set(a.columns) | set(b.columns)) - {"availability_status"})
    for day in a.index.intersection(b.index):
        changed = {}
        for col in columns:
            before, after = a.loc[day].get(col), b.loc[day].get(col)
            before_missing = pd.isna(before) or before == ""
            after_missing = pd.isna(after) or after == ""
            if (before_missing and after_missing) or (str(before) == str(after)):
                continue
            # CSV round-tripping may turn integers into floats.
            if isinstance(before, (int, float)) and isinstance(after, (int, float)) and before == after:
                continue
            changed[col] = {"before": before, "after": after}
        if changed:
            changes.append({"date":day, "fields":changed})
    merged = pd.concat([old.loc[~old["date"].isin(new["date"])], new], ignore_index=True)
    return merged.sort_values("date").reset_index(drop=True), {
        "added": sorted(set(b.index) - set(a.index)), "revisions": changes,
        "overlap_count": len(a.index.intersection(b.index)),
        "missing_from_response": sorted(set(a.index[(a.index >= b.index.min()) & (a.index <= b.index.max())]) - set(b.index)) if len(b) else []}
