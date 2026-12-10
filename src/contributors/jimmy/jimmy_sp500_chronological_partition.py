"""Immutable 60/20/20 date split. Price fields are copied as opaque bytes, never parsed.

Author: Jimmy. No network, modelling, imputation or publication. The input must be
an Agent 1 CSV with an unquoted date column and one physical line per record.
"""
import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(obj, stream, indent=2)
        stream.write("\n")


def partition(source, output, author, contributor):
    if not author.strip() or not re.fullmatch(r"[a-z][a-z0-9_-]*", contributor):
        raise ValueError("Supplied author and stable lowercase contributor required")
    source, output = Path(source), Path(output)
    if output.exists():
        raise FileExistsError("Partition run already exists; use a new run ID")
    manifest_bytes = (source / "manifest.json").read_bytes()
    original = json.loads(manifest_bytes)
    payload = (source / "data.csv").read_bytes()
    if sha(payload) != original["csv_sha256"]:
        raise ValueError("Original snapshot checksum mismatch")
    lines = payload.splitlines(keepends=True)
    header = lines[0].rstrip(b"\r\n").lstrip(b"\xef\xbb\xbf").split(b",") if lines else []
    if header.count(b"date") != 1:
        raise ValueError("One unquoted date column required")
    date_index = header.index(b"date")
    rows = lines[1:]
    dates = []
    for row in rows:
        # No CSV parser or numerical conversion touches any price/held-out field.
        fields = row.rstrip(b"\r\n").split(b",", date_index + 1)
        if len(fields) <= date_index or any(b'"' in p for p in fields[:date_index + 1]):
            raise ValueError("One physical line per observation required")
        value = fields[date_index].decode("ascii")
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError("Canonical ISO date required")
        dates.append(value)
    if len(dates) < 5 or dates != sorted(set(dates)):
        raise ValueError("Need at least five unique chronological observations")
    if (dates[0] != original["observation_start"] or dates[-1] != original["observation_end"]):
        raise ValueError("Manifest date bounds do not match the snapshot")
    n = len(rows)
    cut1, cut2 = n * 3 // 5, n * 4 // 5
    ranges = (("training", 0, cut1), ("validation", cut1, cut2), ("test", cut2, n))
    output.mkdir(parents=True, exist_ok=False)
    summary = {"author": author, "contributor": contributor,
               "created_at": datetime.now(timezone.utc).isoformat(),
               "policy": "Chronological rows; cumulative cutpoints floor(0.6*N), floor(0.8*N); no shuffle",
               "source_dataset_id": original["dataset_id"], "parent_csv_sha256": sha(payload),
               "parent_manifest_sha256": sha(manifest_bytes), "total_observations": n,
               "numeric_values_inspected": False, "holdout_access_authorised": False,
               "label_boundary_policy": "A training forecast label must have target AND availability within training bounds; never borrow held-out prices",
               "partitions": {}}
    for name, start, end in ranges:
        folder = output / name if name == "training" else output / "protected" / name
        folder.mkdir(parents=True, exist_ok=False)
        copied = lines[0] + b"".join(rows[start:end])
        with (folder / "data.csv").open("xb") as stream:
            stream.write(copied)
        info = {"rows": end - start, "percentage": 100 * (end - start) / n,
                "start": dates[start], "end": dates[end - 1], "csv_sha256": sha(copied),
                "csv": (folder / "data.csv").relative_to(output).as_posix(),
                "authorised_for_modelling": name == "training"}
        derived = {"dataset_id": original["dataset_id"], "spec": original["spec"],
                   "observation_start": info["start"], "observation_end": info["end"],
                   "csv_sha256": info["csv_sha256"], "rows": info["rows"],
                   "partition": name, "parent_csv_sha256": sha(payload),
                   "parent_manifest_sha256": sha(manifest_bytes),
                   "source": {"provider": original["spec"]["provider"],
                              "identifier": original["spec"].get("symbol"),
                              "original_retrieved_at": original.get("retrieved_at")},
                   "publication_timestamp": None,
                   "availability_status": "unknown; original annotations preserved",
                   "transformations": ["Chronological row selection; original header and row bytes preserved"],
                   "author": author, "contributor": contributor}
        write_json(folder / "manifest.json", derived)
        write_json(folder / "quality.json", {"row_count": info["rows"], "dates_sorted_unique": True,
                   "checksum_verified": True, "numeric_values_inspected": False,
                   "publication_or_revision_evidence_verified": False, "requires_review": True})
        if sha((folder / "data.csv").read_bytes()) != info["csv_sha256"]:
            raise ValueError("Copied partition checksum failed")
        info["manifest_sha256"] = sha((folder / "manifest.json").read_bytes())
        summary["partitions"][name] = info
    # Verify raw-byte reconstruction without interpreting held-out fields.
    reconstructed = lines[0] + b"".join(b"".join(rows[a:b]) for _, a, b in ranges)
    if sha(reconstructed) != sha(payload):
        raise ValueError("Partition reconstruction does not match source")
    if sha((source / "data.csv").read_bytes()) != summary["parent_csv_sha256"]:
        raise ValueError("Original source changed during split")
    summary["reconstruction_verified"] = True
    write_json(output / "split_manifest.json", summary)
    write_json(output / "training_access.json", {"partition": "training", "authorised": True,
               "start": dates[0], "end": dates[cut1-1],
               "note": "Only training access authorised; publication/revision assumptions remain unverified"})
    (output / "README.md").write_text(
        "# Jimmy's local chronological S&P 500 split\n\n"
        "Original snapshot unchanged. Training may be inspected for research.\n"
        "Validation/test rows were copied and hashed as opaque bytes; prices were not parsed or examined.\n"
        "The protected folder is a workflow boundary, not encryption or an OS access restriction.\n"
        "Do not evaluate held-out partitions without explicit authorisation.\n"
        "All future target labels must remain inside their authorised partition.\n"
        "Unknown historical publication/revision availability remains unresolved.\n",
        encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--contributor", required=True)
    args = parser.parse_args()
    result = partition(args.source, args.output, args.author, args.contributor)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
