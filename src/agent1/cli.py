import argparse
import json
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from .registry import load_registry
from .storage import Storage
from .service import retrieve
from .validation import validate, cutoff_filter
from .providers.base import ProviderError


def main(argv=None):
    parser = argparse.ArgumentParser(description="Agent 1 financial data acquisition; dates are inclusive.")
    parser.add_argument("--root", default=".", help="Artifact directory")
    parser.add_argument("--registry", default="config/datasets.json")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    for cmd in ("fetch", "update", "validate", "metadata", "freeze"):
        p = sub.add_parser(cmd)
        p.add_argument("dataset", help="Internal registry ID")
        if cmd in ("fetch", "update"):
            p.add_argument("--start", required=cmd == "fetch")
            p.add_argument("--end", default=datetime.now(timezone.utc).date().isoformat())
            p.add_argument("--cutoff")
            p.add_argument("--vintage", help="FRED as-of date YYYY-MM-DD")
            if cmd == "update":
                p.add_argument("--overlap-days", type=int, default=90)
        if cmd == "validate":
            p.add_argument("--cutoff")
        if cmd == "freeze":
            p.add_argument("--label", required=True)
    args = parser.parse_args(argv)
    logs = Path(args.root) / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("agent1")
    handler = logging.FileHandler(logs / "requests.log", encoding="utf-8")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    try:
        registry = load_registry(args.registry)
        if args.command == "list":
            print(json.dumps(registry, indent=2))
            return 0
        if args.dataset not in registry:
            raise ValueError(f"Unknown dataset {args.dataset}; use list or add a registry entry.")
        spec = registry[args.dataset]
        store = Storage(args.root)
        logger.info("command=%s dataset=%s provider=%s", args.command, args.dataset, spec["provider"])
        if args.command in ("fetch", "update"):
            if args.command == "update":
                _, meta = store.latest(args.dataset)
                if not meta["observation_end"]:
                    raise ValueError("Cannot incrementally update an empty dataset; use fetch with explicit dates.")
                if args.overlap_days < 0:
                    raise ValueError("Overlap days must be nonnegative.")
                args.start = args.start or (datetime.fromisoformat(meta["observation_end"]) - timedelta(days=args.overlap_days)).date().isoformat()
                args.vintage = args.vintage or meta["request"]["vintage"]
                args.cutoff = args.cutoff or meta["cutoff"]["cutoff"]
            path = retrieve(args.root, args.dataset, spec, args.start, args.end, args.cutoff, args.vintage, args.command == "update")
            output = {"artifact_directory": str(path), "manifest": str(path / "manifest.json"), "quality": str(path / "quality.json")}
        elif args.command == "freeze":
            output = {"frozen_directory": str(store.freeze(args.dataset, args.label))}
        else:
            frame, meta = store.latest(args.dataset)
            output = meta
            if args.command == "validate":
                output = validate(frame, spec, metadata=meta["source"])
                output["cutoff"] = cutoff_filter(frame, args.cutoff or meta["cutoff"]["cutoff"])[1]
                output["requires_review"] |= bool(output["cutoff"]["unknown"] or output["cutoff"]["excluded"])
        print(json.dumps(output, indent=2, default=str))
        logger.info("outcome=success command=%s dataset=%s", args.command, args.dataset)
        return 0
    except (ValueError, OSError, KeyError, ProviderError) as exc:
        print(json.dumps({"error": str(exc)}))
        logger.error("outcome=failure command=%s error=%s", args.command, str(exc))
        return 1
    finally:
        logger.removeHandler(handler)
        handler.close()


if __name__ == "__main__":
    raise SystemExit(main())
