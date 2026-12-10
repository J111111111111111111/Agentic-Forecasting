"""Unexecuted handover: completed-session Yahoo ^GSPC 1m collector and opt-in publisher.

No forecast generation. No network, login or scheduling at import time.
"""
import argparse
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import quote
import zipfile


SYMBOL = "^GSPC"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def configuration(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if cfg.get("symbol") != SYMBOL:
        raise ValueError("This collector accepts the S&P 500 price index ^GSPC only")
    repo = cfg["github_repository"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Set github_repository to owner/repository")
    if not cfg["github_branch"].startswith("data/"):
        raise ValueError("Use a pre-created dedicated data/ branch, never main/master")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", cfg["drive_folder_id"]):
        raise ValueError("Set a raw Google Drive folder ID")
    return cfg


def drive_session(cfg, interactive=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import AuthorizedSession
    token = Path(os.environ["SP500_DRIVE_TOKEN_FILE"]).expanduser().resolve()
    client = Path(os.environ["SP500_GOOGLE_CLIENT_FILE"]).expanduser().resolve()
    repo_root = Path(__file__).resolve().parents[3]
    if token.is_relative_to(repo_root) or client.is_relative_to(repo_root):
        raise ValueError("Store Google credentials/token outside the repository")
    credentials = Credentials.from_authorized_user_file(str(token), [DRIVE_SCOPE]) if token.exists() else None
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        if not interactive:
            raise ValueError("Run drive-login interactively before unattended publishing")
        flow = InstalledAppFlow.from_client_secrets_file(str(client), [DRIVE_SCOPE])
        credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    token.parent.mkdir(parents=True, exist_ok=True)
    token.write_text(credentials.to_json(), encoding="utf-8")
    return AuthorizedSession(credentials)


def check_response(response):
    if not response.ok:
        # Never print response bodies, credential-bearing URLs or authentication headers.
        raise RuntimeError(f"Remote request refused: HTTP {response.status_code}")
    return response.json()


def github_upload(cfg, bundle):
    import requests
    token = os.environ["SP500_GITHUB_TOKEN"]
    session = requests.Session()
    session.headers.update(Authorization="Bearer " + token, Accept="application/vnd.github+json",
                           **{"X-GitHub-Api-Version": "2022-11-28"})
    repo, branch = cfg["github_repository"], cfg["github_branch"]
    # Check branch exists; never create, force-push or merge a branch automatically.
    check_response(session.get(f"https://api.github.com/repos/{repo}/branches/{quote(branch, safe='')}", timeout=30))
    content = bundle.read_bytes()
    path = "shared_data/yahoo_sp500_1min/" + bundle.parent.name + "/" + bundle.name
    url = f"https://api.github.com/repos/{repo}/contents/{quote(path, safe='/')}"
    old = session.get(url, params={"ref": branch}, timeout=30)
    expected = hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()
    if old.status_code == 200:
        meta = old.json()
        if meta.get("sha") != expected:
            raise ValueError("Existing GitHub artifact has different bytes; refusing overwrite")
        return {"url": meta["html_url"], "blob_sha": expected, "already_present": True}
    if old.status_code != 404:
        check_response(old)
    created = check_response(session.put(url, json={
        "message": "Archive Yahoo ^GSPC 1min completed-session research data " + bundle.parent.name,
        "content": base64.b64encode(content).decode(), "branch": branch}, timeout=60))
    if created["content"]["sha"] != expected:
        raise ValueError("GitHub returned an unexpected uploaded blob SHA")
    return {"url": created["content"]["html_url"], "blob_sha": expected,
            "commit": created["commit"]["sha"]}


def drive_upload(cfg, bundle):
    session = drive_session(cfg)
    parent = cfg["drive_folder_id"]
    folder = check_response(session.get(f"https://www.googleapis.com/drive/v3/files/{parent}",
        params={"fields":"id,mimeType,capabilities(canAddChildren)","supportsAllDrives":"true"}, timeout=30))
    if folder.get("mimeType") != "application/vnd.google-apps.folder" or not folder.get("capabilities", {}).get("canAddChildren"):
        raise ValueError("Drive destination is not a writable folder")
    content = bundle.read_bytes()
    sha, md5 = digest(bundle), hashlib.md5(content).hexdigest()
    remote_name = "sp500_yahoo_1min_" + bundle.parent.name + ".zip"
    # Query only a fixed folder/name, with a bounded result count. No arbitrary user strings.
    q = f"'{parent}' in parents and trashed = false and name = '{remote_name}'"
    listing = check_response(session.get("https://www.googleapis.com/drive/v3/files",
        params={"q":q,"fields":"files(id,md5Checksum,webViewLink)","pageSize":100,
                "supportsAllDrives":"true","includeItemsFromAllDrives":"true"}, timeout=30))
    if listing.get("files"):
        if len(listing["files"]) != 1 or listing["files"][0].get("md5Checksum") != md5:
            raise ValueError("Drive filename collision or differing bytes; refusing duplicate upload")
        return listing["files"][0] | {"already_present": True}
    # Use a generated ID for readback. A retry checks the filename/hash first;
    # a timeout still requires operator review if the listing is not yet consistent.
    ids = check_response(session.get("https://www.googleapis.com/drive/v3/files/generateIds",
        params={"count":1,"space":"drive"}, timeout=30))
    file_id = ids["ids"][0]
    meta = {"id":file_id,"name":remote_name,"parents":[parent],
            "description":"Yahoo ^GSPC 1min research archive; historical availability/revisions unverified; SHA256 " + sha}
    boundary = "sp500_upload_boundary"
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode()
            + json.dumps(meta).encode() + f"\r\n--{boundary}\r\nContent-Type: application/zip\r\n\r\n".encode()
            + content + f"\r\n--{boundary}--\r\n".encode())
    check_response(session.post("https://www.googleapis.com/upload/drive/v3/files",
        params={"uploadType":"multipart","supportsAllDrives":"true","fields":"id"},
        headers={"Content-Type":"multipart/related; boundary="+boundary}, data=body, timeout=90))
    result = check_response(session.get(f"https://www.googleapis.com/drive/v3/files/{file_id}",
        params={"fields":"id,parents,md5Checksum,webViewLink","supportsAllDrives":"true"}, timeout=30))
    if result.get("md5Checksum") != md5 or parent not in result.get("parents", []):
        raise ValueError("Drive readback checksum/destination mismatch")
    return result


def upload(cfg, folder):
    folder = Path(folder).resolve()
    manifest = json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    if manifest.get("symbol") != SYMBOL or manifest.get("interval") != "1m":
        raise ValueError("Not a collector-generated SPX minute bundle")
    bundle = folder/"bundle.zip"
    seal = json.loads((folder/"seal.json").read_text(encoding="utf-8"))
    if digest(folder/"manifest.json") != seal["manifest_sha256"]:
        raise ValueError("Manifest checksum mismatch")
    if folder.name != manifest["session_date"] or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", folder.name):
        raise ValueError("Collection folder/session identity mismatch")
    if digest(bundle) != seal["bundle_sha256"]:
        raise ValueError("Bundle checksum mismatch")
    for name, sha in manifest["files_sha256"].items():
        if name not in ("data.csv","yfinance_response.csv","daily_response.csv","quality.json"):
            raise ValueError("Unexpected bundle component")
        if digest(folder/name) != sha:
            raise ValueError("Saved collection component changed")
    # Recheck remote state even if a local receipt exists, so failed/ambiguous
    # uploads can be retried without repeating acquisition or overwriting data.
    receipt = {"bundle_sha256":seal["bundle_sha256"],"destinations":{}}
    for name, action in (("github",github_upload),("drive",drive_upload)):
        try:
            receipt["destinations"][name] = {"status":"verified","result":action(cfg,bundle)}
        except Exception as exc:
            receipt["destinations"][name] = {"status":"failed","error_type":type(exc).__name__}
        save(folder/"upload_receipt.json", receipt)
    if any(x["status"] != "verified" for x in receipt["destinations"].values()):
        raise RuntimeError("Some uploads failed; inspect upload_receipt.json and retry upload only")
    return receipt


def collect(cfg, requested=None, publish=False, allow_gaps=False):
    import exchange_calendars as xcals
    import numpy as np
    import pandas as pd
    import yfinance as yf
    now = pd.Timestamp.now(tz="UTC")
    cal = xcals.get_calendar("XNYS", start=(now-timedelta(days=14)).date(), end=(now+timedelta(days=2)).date())
    eligible = [s for s in cal.sessions if cal.session_close(s)+timedelta(hours=1) <= now]
    day = pd.Timestamp(requested).date() if requested else eligible[-1].date()
    if not cal.is_session(str(day)) or cal.session_close(str(day))+timedelta(hours=1) > now:
        raise ValueError("Require a completed XNYS session, at least one hour after close")
    if day < (now-timedelta(days=6)).date():
        raise ValueError("This collector intentionally limits requests to the recent six days")
    root = Path(cfg["output_root"]).expanduser().resolve()
    folder = root/str(day)
    root.mkdir(parents=True, exist_ok=True)
    if folder.exists():
        if not (folder/"seal.json").exists():
            raise ValueError("Incomplete local attempt preserved; review it before selecting a fresh output root")
        if publish:
            upload(cfg,folder)
        return {"date":str(day),"status":"existing collection retained","published":publish}
    folder.mkdir()
    save(folder/"attempt.json",{"symbol":SYMBOL,"session_date":str(day),"started_at":str(now)})
    try:
        ticker = yf.Ticker(SYMBOL)
        start = pd.Timestamp(day).tz_localize("America/New_York")
        end = start+pd.DateOffset(days=1)
        frame = None
        for attempt in range(2):
            try:
                frame = ticker.history(start=start,end=end,interval="1m",prepost=False,
                    auto_adjust=False,back_adjust=False,repair=False,actions=False,keepna=True,timeout=30)
                if frame.empty:
                    raise ValueError("Yahoo returned no minute observations")
                break
            except Exception:
                if attempt == 1:
                    raise RuntimeError("Yahoo minute retrieval failed after two attempts") from None
                time.sleep(2)
        retrieved = datetime.now(timezone.utc).isoformat()
        frame.to_csv(folder/"yfinance_response.csv")
        if frame.index.tz is None:
            raise ValueError("Yahoo supplied timezone-naive timestamps")
        t = frame.index.tz_convert("UTC")
        if t.has_duplicates or not t.is_monotonic_increasing:
            raise ValueError("Duplicate or unordered minute timestamps")
        op, cl = cal.session_open(str(day)),cal.session_close(str(day))
        if ((t < op) | (t > cl)).any():
            raise ValueError("Unexpected off-session observations; review raw response")
        values = frame[["Open","High","Low","Close"]].to_numpy(float)
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Missing/nonpositive OHLC; no imputation authorised")
        if ((frame.High < frame[["Open","Low","Close"]].max(axis=1)) |
            (frame.Low > frame[["Open","High","Close"]].min(axis=1))).any():
            raise ValueError("Invalid OHLC bounds")
        expected = pd.date_range(op,cl,freq="min",inclusive="left")
        missing_left = expected.difference(t)
        missing_right = (expected+pd.Timedelta(minutes=1)).difference(t)
        quality = {"rows":len(frame),"missing_start_label_minutes":[str(x) for x in missing_left],
            "missing_end_label_minutes":[str(x) for x in missing_right],
            "publication_times_verified":False,"historical_revisions_verified":False,
            "terminal_minute_close":float(frame.Close.iloc[-1]),"terminal_timestamp_utc":str(t[-1]),
            "daily_yahoo_close":None,"daily_close_status":"not retrieved",
            "warning":"Bar labels and Yahoo current history are not verified original publication or official closing-index evidence."}
        data = frame.copy()
        data.index = t
        data.index.name = "timestamp_utc"
        data.to_csv(folder/"data.csv")
        try:
            daily = ticker.history(start=start,end=end,interval="1d",auto_adjust=False,
                                  back_adjust=False,repair=False,actions=False,keepna=True,timeout=30)
            daily.to_csv(folder/"daily_response.csv")
            matching = daily[[x.date()==day for x in daily.index]]
            if len(matching)==1 and np.isfinite(float(matching.Close.iloc[0])):
                quality["daily_yahoo_close"] = float(matching.Close.iloc[0])
                quality["daily_close_status"] = "same-date Yahoo comparison, not independent official verification"
                quality["terminal_minus_daily_points"] = quality["terminal_minute_close"]-quality["daily_yahoo_close"]
        except Exception:
            quality["daily_close_status"] = "daily comparison retrieval failed"
        save(folder/"quality.json",quality)
        if missing_left.size and missing_right.size and not allow_gaps:
            raise ValueError("Minute gaps retained; collection not sealed/uploaded without --allow-gaps")
        files = ["data.csv","yfinance_response.csv","quality.json"]
        if (folder/"daily_response.csv").exists():files.append("daily_response.csv")
        manifest = {"symbol":SYMBOL,"dataset_id":"sp500_price_yahoo_1min","interval":"1m",
            "unit":"index_points","session_date":str(day),"retrieved_at_utc":retrieved,
            "source_url":"https://finance.yahoo.com/quote/%5EGSPC/history/",
            "raw_format":"yfinance dataframe CSV, NOT original HTTP response",
            "session_open_utc":str(op),"session_close_utc":str(cl),"allow_gaps":allow_gaps,
            "files_sha256":{name:digest(folder/name) for name in files},
            "collector_sha256":digest(__file__),"versions":{n:importlib.metadata.version(n)
                for n in ("yfinance","pandas","numpy","exchange-calendars")},
            "submitted_forecast_input":False,"research_only":True}
        save(folder/"manifest.json",manifest)
        bundle = folder/"bundle.zip"
        with zipfile.ZipFile(bundle,"x",zipfile.ZIP_DEFLATED) as z:
            for name in files+["manifest.json"]:z.write(folder/name,name)
        save(folder/"seal.json",{"bundle_sha256":digest(bundle),"manifest_sha256":digest(folder/"manifest.json")})
        if publish:upload(cfg,folder)
        return {"date":str(day),"status":"saved","rows":len(frame),"published":publish}
    except Exception as exc:
        save(folder/"failure.json",{"error_type":type(exc).__name__,
             "at_utc":datetime.now(timezone.utc).isoformat(),"action":"Inspect local artifacts; never substitute stale/fabricated observations"})
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",required=True)
    sub=p.add_subparsers(dest="command",required=True)
    c=sub.add_parser("collect");c.add_argument("--date");c.add_argument("--publish",action="store_true")
    c.add_argument("--allow-gaps",action="store_true")
    u=sub.add_parser("upload");u.add_argument("folder")
    sub.add_parser("drive-login")
    a=p.parse_args()
    try:
        cfg=configuration(a.config)
        if a.command=="drive-login":
            drive_session(cfg,interactive=True);result={"google_login":"saved privately"}
        elif a.command=="upload":result=upload(cfg,a.folder)
        else:result=collect(cfg,a.date,a.publish,a.allow_gaps)
        print(json.dumps(result,indent=2));return 0
    except Exception as exc:
        print(json.dumps({"status":"failed","error_type":type(exc).__name__,
                          "action":"Check private configuration/receipts; no credentials printed"}));return 1


if __name__=="__main__":
    sys.exit(main())
