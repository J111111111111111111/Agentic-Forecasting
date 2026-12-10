"""Training-only diagnostics for an intact Jimmy bounded-search bundle.

Realised movement/reversal groups describe errors retrospectively, never predictors.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.agent2.data import load_snapshot, utc
from src.agent2.factors import factor_at
from src.agent2.records import write_json
from .jimmy_sp500_bounded_research import verify


def diagnose(run, output):
    root = Path(run)
    verify(root)
    protocol = json.loads((root / "protocol.json").read_text(encoding="utf-8"))
    cfg = protocol["config"]
    frame, quality = load_snapshot(cfg["datasets"][cfg["price_dataset"]], cfg["access"], cfg["timing"])
    groups, comparisons, worst, audits = [], [], [], []
    for candidate in protocol["candidates"]:
        result = json.loads((root / candidate["id"] / "result.json").read_text(encoding="utf-8"))
        if result["status"] != "complete":
            raise ValueError("Diagnose completed candidates only")
        pieces = []
        for i, fold in enumerate(protocol["folds"]):
            path = root / candidate["id"] / f"fold-{i}-predictions.csv"
            p = pd.read_csv(path)
            audit = json.loads((path.parent / f"fold-{i}-audit.json").read_text(encoding="utf-8"))
            for entry in audit["result"]["fit_audit"]:
                assert utc(entry["latest_label_available"]) <= utc(entry["origin"])
                assert all(utc(t) < utc(entry["origin"]) for t in entry["train_origins"])
            assert all(utc(t).date() <= pd.Timestamp(cfg["access"]["end"]).date() for t in p.target_time)
            assert all(utc(a) <= utc(o) for a, o in zip(p.base_available_at, p.origin))
            p["fold"] = i
            pieces.append(p)
            audits.append({"candidate": candidate["id"], "fold": i,
                           "fit_records": len(audit["result"]["fit_audit"]),
                           "failed_origins": audit["result"]["failed_origins"],
                           "excluded_count": len(audit["result"]["excluded_origins"])})
        p = pd.concat(pieces, ignore_index=True)
        p["ape"] = 100 * abs(p.predicted-p.actual)/p.actual
        p["accuracy_marks"] = np.maximum(0, 50-5*p.ape)
        p["realised_return"] = p.actual/p.base-1
        momentum, vol = {}, {}
        for o in p.origin.unique():
            momentum[o] = factor_at(frame, utc(o), cfg["factors"][0])[0]
            vol[o] = factor_at(frame, utc(o), {"kind":"volatility", "lookback":20})[0]
        p["momentum"] = p.origin.map(momentum)
        p["pre_origin_volatility20"] = p.origin.map(vol)
        p["realised_large_move"] = abs(p.realised_return) >= .02
        p["realised_reversal"] = p.momentum*p.realised_return < 0
        p["high_pre_origin_volatility"] = p.pre_origin_volatility20 >= .01
        bench = p[p.model == "no_change"].set_index("origin")
        model = p[p.model == candidate["model"]["name"]].set_index("origin")
        assert set(bench.index) == set(model.index)
        for dimension in ("fold", "realised_large_move", "realised_reversal", "high_pre_origin_volatility"):
            for value, rows in model.groupby(dimension):
                b = bench.loc[rows.index]
                groups.append({"candidate":candidate["id"], "dimension":dimension, "group":str(value),
                               "n":len(rows), "mape":float(rows.ape.mean()), "benchmark_mape":float(b.ape.mean()),
                               "paired_mape_difference":float((rows.ape-b.ape).mean()),
                               "worst_ape":float(rows.ape.max()), "benchmark_worst_ape":float(b.ape.max())})
        comparisons.append({"candidate":candidate["id"], "metrics":result["metrics"],
                            "tail_gate":result["tail_gate"], "mean_accuracy_marks":float(model.accuracy_marks.mean()),
                            "benchmark_mean_accuracy_marks":float(bench.accuracy_marks.mean()),
                            "origins_beating_benchmark":int((model.ape < bench.ape).sum()), "origins":len(model)})
        for origin, row in model.nlargest(5,"ape").iterrows():
            worst.append({"candidate":candidate["id"], "origin":origin, "target":row.target_time,
                          "actual":row.actual,"predicted":row.predicted,"ape":row.ape,
                          "benchmark_ape":float(bench.loc[origin,"ape"]),
                          "realised_return":row.realised_return,"momentum":row.momentum,
                          "pre_origin_volatility20":row.pre_origin_volatility20})
    result = {"scope":"training diagnostics only; realised groups are not available as predictors",
              "definitions":{"large_move":"abs(realised target/base return)>=0.02",
                             "reversal":"pre-origin momentum * realised return < 0",
                             "high_volatility":"20 daily log-return sample SD>=0.01, unannualised",
                             "accuracy_marks":"max(0,50-5*APE_percent); descriptive historical average only"},
              "comparisons":comparisons,"groups":groups,"worst":worst,"audits":audits,
              "source_quality":quality,"independence_claim":False}
    write_json(output,result,exclusive=True)
    return result


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    result=diagnose(args.run,args.output)
    print(json.dumps({"output":args.output,"candidates":[c["candidate"] for c in result["comparisons"]],
                      "audit_checks":"passed; inspect the saved diagnostics for full results"}))
