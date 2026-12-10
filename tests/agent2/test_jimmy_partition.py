"""Synthetic opaque holdout sentinels: no real dataset values are opened here."""
import hashlib
import json
from pathlib import Path
import pytest
from src.contributors.jimmy.jimmy_sp500_chronological_partition import partition


def fixture(tmp_path, n=11):
    source = tmp_path / "source"
    source.mkdir()
    raw = b"date,value,dataset_id,unit,source,available_at\r\n"
    raw += b"".join(f"2010-01-{i+1:02d},OPAQUE_DO_NOT_PARSE,s,index_points,synthetic,\r\n".encode() for i in range(n))
    (source / "data.csv").write_bytes(raw)
    (source / "manifest.json").write_text(json.dumps({"dataset_id": "s", "spec": {"unit": "index_points", "provider": "synthetic"},
        "observation_start": "2010-01-01", "observation_end": f"2010-01-{n:02d}",
        "csv_sha256": hashlib.sha256(raw).hexdigest()}))
    return source


def test_partition_rounding_no_shuffle_opaque_values_and_byte_integrity(tmp_path):
    source = fixture(tmp_path)
    before = (source / "data.csv").read_bytes()
    out = tmp_path / "split"
    s = partition(source, out, "Jimmy", "jimmy")
    assert [p["rows"] for p in s["partitions"].values()] == [6, 2, 3]
    assert s["partitions"]["training"]["end"] < s["partitions"]["validation"]["start"]
    assert s["partitions"]["validation"]["end"] < s["partitions"]["test"]["start"]
    assert not s["numeric_values_inspected"]
    assert s["reconstruction_verified"]
    copied = [out / p["csv"] for p in s["partitions"].values()]
    recombined = copied[0].read_bytes() + b"".join(p.read_bytes().split(b"\n", 1)[1] for p in copied[1:])
    assert before == recombined == (source / "data.csv").read_bytes()
    assert not s["partitions"]["test"]["authorised_for_modelling"]


def test_existing_run_never_overwritten(tmp_path):
    source = fixture(tmp_path)
    out = tmp_path / "split"
    partition(source, out, "Jimmy", "jimmy")
    with pytest.raises(FileExistsError):
        partition(source, out, "Jimmy", "jimmy")


def test_hash_mismatch_fails_before_partition(tmp_path):
    source = fixture(tmp_path)
    with (source / "data.csv").open("ab") as p:
        p.write(b"tampered")
    out = tmp_path / "split"
    with pytest.raises(ValueError, match="checksum"):
        partition(source, out, "Jimmy", "jimmy")
    assert not out.exists()


def test_training_manifest_works_with_agent2_preflight(tmp_path):
    source = fixture(tmp_path)
    out = tmp_path / "split"
    result = partition(source, out, "Jimmy", "jimmy")
    m = json.loads((out / "training/manifest.json").read_text())
    assert m["dataset_id"] == "s"
    assert m["observation_end"] == result["partitions"]["training"]["end"]
    assert m["csv_sha256"] == result["partitions"]["training"]["csv_sha256"]


def test_agent1_date_column_after_opaque_prices(tmp_path):
    source = fixture(tmp_path)
    raw = b"Close,date,unit\n" + b"".join(
        f"NOT_A_NUMBER,2010-01-{i+1:02d},index_points\n".encode() for i in range(11))
    (source / "data.csv").write_bytes(raw)
    meta = json.loads((source / "manifest.json").read_text())
    meta["csv_sha256"] = hashlib.sha256(raw).hexdigest()
    (source / "manifest.json").write_text(json.dumps(meta))
    s = partition(source, tmp_path / "split", "Jimmy", "jimmy")
    assert s["reconstruction_verified"]
    assert s["partitions"]["training"]["end"] == "2010-01-06"
