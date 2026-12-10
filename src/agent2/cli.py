"""Offline CLI. All output is inspectable JSON; no network or credentials required."""
import argparse
import json
from pathlib import Path
from . import library, records
from .models import SUPPORTED
from .planning import plan, data_request


def main(argv=None):
    parser = argparse.ArgumentParser(description="Agent 2 quantitative research; no official forecast promotion")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("models")
    p = commands.add_parser("demo")
    p.add_argument("--output", required=True, help="New directory; synthetic data only")
    p = commands.add_parser("plan")
    p.add_argument("question")
    p = commands.add_parser("data-request")
    p.add_argument("--author", required=True)
    p.add_argument("--start")
    p.add_argument("--end")
    methods = commands.add_parser("methods").add_subparsers(dest="action", required=True)
    methods.add_parser("list")
    methods.add_parser("references")
    p = methods.add_parser("search")
    p.add_argument("query")
    p = methods.add_parser("propose")
    p.add_argument("path")
    p = methods.add_parser("approve")
    p.add_argument("path")
    p.add_argument("--reviewer", required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--human-confirmed", action="store_true")
    experiments = commands.add_parser("experiment").add_subparsers(dest="action", required=True)
    p = experiments.add_parser("run")
    p.add_argument("--config", required=True)
    p.add_argument("--output", default="data/agent2/experiments")
    for name in ("inspect", "validate", "reproduce", "report"):
        p = experiments.add_parser(name)
        p.add_argument("path")
    p = experiments.add_parser("compare")
    p.add_argument("paths", nargs="+")
    p = experiments.add_parser("index")
    p.add_argument("root")
    for key in ("contributor", "market", "hypothesis", "methods", "factors", "status"):
        p.add_argument(f"--{key}")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            from .demo import demo
            output = demo(args.output)
        elif args.command == "models":
            output = {"implemented": list(SUPPORTED), "status": "experimental"}
        elif args.command == "plan":
            output = plan(args.question)
        elif args.command == "data-request":
            output = data_request(args.author, args.start, args.end)
        elif args.command == "methods":
            if args.action == "references":
                output = json.loads((library.DEFAULT_LIBRARY / "catalogue.json").read_text())
            elif args.action == "propose":
                output = {"pending": str(library.propose(args.path))}
            elif args.action == "approve":
                output = {"accepted": str(library.approve(args.path, args.reviewer, args.sha256, args.human_confirmed))}
            else:
                output = library.search(getattr(args, "query", ""))
        elif args.action == "run":
            output = {"experiment": str(records.run_experiment(args.config, args.output))}
        elif args.action == "inspect":
            cfg = records.load_config(args.path)
            from .data import load_snapshot
            output = {name: load_snapshot(spec, cfg["access"], cfg["timing"])[1] for name, spec in cfg["datasets"].items()}
        elif args.action == "validate":
            output = records.verify_bundle(args.path)
        elif args.action == "reproduce":
            output = records.reproduce(args.path)
        elif args.action == "report":
            records.verify_bundle(args.path)
            print((Path(args.path) / "report.md").read_text())
            return 0
        elif args.action == "compare":
            output = records.compare(args.paths)
        else:
            output = records.index_experiments(args.root, **{k: getattr(args, k) for k in
                ("contributor", "market", "hypothesis", "methods", "factors", "status")})
        print(json.dumps(output, indent=2, default=str, allow_nan=False))
        return 0
    except (ValueError, KeyError, OSError) as exc:
        print(json.dumps({"error": str(exc), "type": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
