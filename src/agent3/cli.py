"""Offline operator CLI; never creates group approval, fits models or fetches data."""
import argparse
import json
from pathlib import Path
from .operator import read_json, write_json, spec_hash, validate_spec, run, verify, reproduce


def main(argv=None):
    p = argparse.ArgumentParser(description="Agent 3 approved frozen-model operator")
    sub = p.add_subparsers(dest="command", required=True)
    q = sub.add_parser("spec-hash")
    q.add_argument("path")
    for name in ("approval-template", "data-request"):
        q = sub.add_parser(name)
        q.add_argument("--spec", required=True)
        q.add_argument("--output", required=True)
        if name == "data-request":
            q.add_argument("--cutoff", required=True)
    q = sub.add_parser("run")
    q.add_argument("--request", required=True)
    q.add_argument("--output", default="data/agent3/runs")
    for name in ("verify", "reproduce"):
        q = sub.add_parser(name)
        q.add_argument("path")
    q = sub.add_parser("demo")
    q.add_argument("--output", required=True, help="New directory for artificial fixtures")
    a = p.parse_args(argv)
    try:
        if a.command == "spec-hash":
            spec = read_json(a.path)
            validate_spec(spec)
            output = {"spec_sha256": spec_hash(spec)}
        elif a.command in ("approval-template", "data-request"):
            spec = read_json(a.spec)
            validate_spec(spec)
            if a.command == "approval-template":
                output = {"status": "pending", "scope": "frozen_model_execution", "spec_sha256": spec_hash(spec),
                          "group_approval_attested": False, "approved_by": [], "approved_at": None,
                          "decision_reference": None, "note": "Only the human team may supply an actual group decision"}
            else:
                from src.agent2.data import utc
                output = {"status": "proposed_not_submitted", "cutoff": str(utc(a.cutoff)),
                          "model_spec_sha256": spec_hash(spec), "datasets": spec["datasets"],
                          "requirements": ["Agent 1 frozen inference-only CSV/manifest with exact checksums",
                                           "Verified per-row publication timestamps and revision/vintage evidence",
                                           "No post-cutoff observations or unfinished daily bars",
                                           "No validation/test/holdout data; no silent fills or substitutions"],
                          "network_called": False}
            Path(a.output).parent.mkdir(parents=True, exist_ok=True)
            write_json(a.output, output)
        elif a.command == "run":
            output = {"run_directory": str(run(a.request, a.output))}
        elif a.command == "verify":
            output = verify(a.path)
        elif a.command == "reproduce":
            output = reproduce(a.path)
        else:
            from .demo import demonstrate
            output = demonstrate(a.output)
        print(json.dumps(output, indent=2, allow_nan=False))
        return 0
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc), "type": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
