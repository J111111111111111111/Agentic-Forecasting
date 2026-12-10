"""Jimmy's source comparison; no forecasts, model fitting or protected files."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

import exchange_calendars as xcals
import numpy as np
import pandas as pd

from src.agent2.records import write_json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare(archive, daily, output):
    archive, daily, output = Path(archive), Path(daily), Path(output)
    if sha(archive) != "2cbb8f3cd9c2ac904a9166d066d41c0b127a6babe45d85e67b1e140c46c99ed5":
        raise ValueError("Unexpected user archive version")
    if sha(daily) != "e8322aea157372772543ed82d4bfd52b8a67ba334b992fe4dd96effe7a96e667":
        raise ValueError("Unexpected original shared Yahoo daily version")
    output.mkdir(parents=True, exist_ok=False)
    prices = pd.read_csv(daily)
    assert prices.date.is_unique
    reference = prices.set_index("date")
    cal = xcals.get_calendar("XNYS", start="2024-01-01", end="2026-11-04")
    rows, failures = [], []
    with zipfile.ZipFile(archive) as outer:
        files = sorted(f.filename for f in outer.infolist()
                       if re.search(r"/\d{8}_1min\.zip$", f.filename) and "__MACOSX" not in f.filename)
        for name in files:
            day = pd.Timestamp(re.search(r"(\d{8})_1min", name).group(1)).strftime("%Y-%m-%d")
            try:
                with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                    names = [n for n in inner.namelist() if n.endswith("SPX.csv") and "__MACOSX" not in n]
                    if len(names) != 1:
                        raise ValueError("Expected exactly one SPX.csv")
                    f = pd.read_csv(io.BytesIO(inner.read(names[0])), encoding="utf-8-sig")
                t = pd.to_datetime(f["时间"], errors="raise")
                for c in ("开盘价", "收盘价", "最高价", "最低价", "成交量"):
                    f[c] = pd.to_numeric(f[c], errors="raise")
                assert f["代码"].eq("SPX").all()
                r = {"date":day,"rows":len(f),"first_timestamp":str(t.min()),"last_timestamp":str(t.max()),
                     "duplicate_timestamps":int(t.duplicated().sum()),"sorted":bool(t.is_monotonic_increasing),
                     "missing_ohlc":int(f[["开盘价","收盘价","最高价","最低价"]].isna().sum().sum()),
                     "zero_volume_rows":int(f["成交量"].eq(0).sum()),
                     "invalid_ohlc_rows":int(((f["最高价"] < f[["开盘价","收盘价","最低价"]].max(axis=1)) |
                                             (f["最低价"] > f[["开盘价","收盘价","最高价"]].min(axis=1))).sum()),
                     "is_exchange_session":bool(cal.is_session(day))}
                if not cal.is_session(day):
                    rows.append(r)
                    continue
                op, cl = cal.session_open(day), cal.session_close(day)
                scores = {}
                for zone in ("Asia/Shanghai","UTC","America/New_York"):
                    stamp = t.dt.tz_localize(zone).dt.tz_convert("UTC")
                    scores[zone] = int(((stamp >= op) & (stamp <= cl)).sum())
                r.update({"timezone_fit_"+k.replace("/","_"):v for k,v in scores.items()})
                # Explicit hypothesis, never assigned as verified source metadata.
                stamp = t.dt.tz_localize("Asia/Shanghai").dt.tz_convert("UTC")
                ordered = f.assign(stamp=stamp).sort_values("stamp")
                inside = ordered[(ordered.stamp >= op) & (ordered.stamp <= cl)]
                expected = pd.date_range(op,cl,freq="min",inclusive="left")
                actual = pd.DatetimeIndex(stamp)
                r.update(session_open_utc=str(op),session_close_utc=str(cl),
                         missing_minutes_left_label=len(expected.difference(actual)),
                         missing_minutes_right_label=len((expected+pd.Timedelta(minutes=1)).difference(actual)),
                         outside_session_rows=int(((stamp < op) | (stamp > cl)).sum()),
                         last_record_close=float(ordered["收盘价"].iloc[-1]))
                for label, subset in (("at_close",ordered[ordered.stamp == cl]),
                                      ("pre_close",ordered[(ordered.stamp >= op) & (ordered.stamp < cl)]),
                                      ("session_last",inside)):
                    r[label] = None if subset.empty else float(subset["收盘价"].iloc[-1])
                if day in reference.index:
                    base = float(reference.loc[day,"value"])
                    r["daily_reference"] = base
                    for key in ("last_record_close","at_close","pre_close","session_last"):
                        if r[key] is not None:
                            r[key+"_difference"] = r[key]-base
                            r[key+"_abs_pct_difference"] = 100*abs(r[key]-base)/base
                rows.append(r)
            except Exception as exc:
                failures.append({"date":day,"error_type":type(exc).__name__,"error":str(exc)})
    result = pd.DataFrame(rows).sort_values("date")
    assert result.date.is_unique
    result.to_csv(output/"per_day_comparison.csv",index=False)
    overlap = result[result.daily_reference.notna()]
    stats = {}
    for key in ("last_record_close","at_close","pre_close","session_last"):
        v = overlap[key+"_difference"].dropna()
        stats[key] = {"n":len(v),"mean_abs_points":float(v.abs().mean()),
                      "max_abs_points":float(v.abs().max()),"within_0_01_points":int((v.abs()<=.010001).sum()),
                      "within_0_1_points":int((v.abs()<=.100001).sum()),
                      "within_1_point":int((v.abs()<=1).sum()),
                      "mean_abs_pct":float(overlap[key+"_abs_pct_difference"].mean())}
    expected_dates = {str(s.date()) for s in cal.sessions if result.date.min()<=str(s.date())<=result.date.max()}
    summary = {"author":"Jimmy","scope":"source comparison only; no model evaluation",
               "archive_sha256":sha(archive),"daily_sha256":sha(daily),"daily_archives":len(files),
               "parsed_spx_files":len(result),"failures":failures,"minute_rows":int(result.rows.sum()),
               "archive_filename_range":[result.date.min(),result.date.max()],
               "reference_range":[prices.date.min(),prices.date.max()],
               "overlap_dates":len(overlap),"overlap_range":[overlap.date.min(),overlap.date.max()],
               "archive_non_session_dates":result.loc[~result.is_exchange_session,"date"].tolist(),
               "missing_archive_session_dates":sorted(expected_dates-set(result.date)),
               "duplicate_timestamps":int(result.duplicate_timestamps.sum()),
               "unsorted_files":int((~result.sorted).sum()),"missing_ohlc":int(result.missing_ohlc.sum()),
               "invalid_ohlc_rows":int(result.invalid_ohlc_rows.sum()),
               "zero_volume_rows":int(result.zero_volume_rows.sum()),
               "timezone_session_row_counts":{c:int(result[c].sum()) for c in result if c.startswith("timezone_fit")},
               "files_complete_left_label":int(result.missing_minutes_left_label.eq(0).sum()),
               "files_complete_right_label":int(result.missing_minutes_right_label.eq(0).sum()),
               "outside_session_rows_shanghai_hypothesis":int(result.outside_session_rows.sum()),
               "comparison":stats,"timezone_verified":False,"historical_publication_verified":False,
               "warning":"Agreement with Yahoo is not independent proof of official close or historical availability."}
    write_json(output/"summary.json",summary,exclusive=True)
    write_json(output/"checksums.json",{p.name:sha(p) for p in output.iterdir() if p.is_file()},exclusive=True)
    return summary


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True);p.add_argument("--daily",required=True);p.add_argument("--output",required=True)
    a=p.parse_args()
    print(json.dumps(compare(a.archive,a.daily,a.output),indent=2))
