# Yahoo S&P 500 one minute collector handover

Preparedon 3 November 2026. **Written but not executed, imported, tested, scheduled or published by Codex.** Another person must review and test it before unattended use. Requirements below are proposed compatible ranges, not a tested dependency lock. No Yahoo download or upload has been performed with this code.

This standalone contributor prototype collects the actual S&P 500 price index (`^GSPC`), never SPY/futures/CFDs. It uses Yahoo via the unofficial yfinance library. It does not change Agent 1's existing daily adapter, Agent 2 models, protected partitions or existing automations. It does not restart prospective forecasting from the static ZIP. This is a new acquisition tool, not a forecast service.

## What it does

One run selects the latest XNYS session that closed at least one hour ago, including DST and early closes. It requests that day's one-minute bars in one batch, not one AI call per minute. An explicit recent `--date YYYY-MM-DD` is supported. Requests are deliberately limited to the recent six calendar days; Yahoo availability can be shorter or change. There is no promise of long-history backfill or continuous coverage.

It preserves yfinance's returned dataframe as CSV plus UTC-normalised data, checks timezone awareness, order/duplicates, positive finite OHLC and OHLC bounds, and records missing minutes under both start/end labelling hypotheses. No fill, adjustment or repair occurs. A separate same-date Yahoo daily request provides a close comparison when available; neither that value nor the terminal minute is certified as the official close. A missing daily comparison is labelled rather than invented. Raw here means **yfinance dataframe output, not the original HTTP response**.

Local artifacts under `data/yahoo_sp500_1min/YYYY-MM-DD/` are data.csv, yfinance_response.csv, optional daily_response.csv, quality.json, manifest.json, bundle.zip and seal.json, plus private attempt/failure/upload receipts outside the ZIP. SHA-256, package versions, retrieval time and collector hash are saved. Retrieval times do not prove original historical publication; revisions remain unknown. Every output is research-only and is not automatically an eligible coursework submission input.

With `--publish`, a sealed ZIP is uploaded to BOTH destinations:

- GitHub: `shared_data/yahoo_sp500_1min/YYYY-MM-DD/bundle.zip` on an explicitly configured, already-existing `data/` branch. The script never updates main/master, creates/merges PRs, force-pushes or replaces an existing differing artifact.
- Drive: `sp500_yahoo_1min_YYYY-MM-DD.zip` in the configured folder. New uploads get a metadata/checksum readback; identical existing artifacts are reused, differing collisions refused. No sharing permissions are changed.

GitHub blob SHA and Drive MD5 provide independent transport checks; SHA-256 remains the artifact identity. Uploads are not transactional across services: one may succeed while the other fails. Each result is preserved in upload_receipt.json, and the upload-only command can reconcile/retry without another acquisition. Ambiguous remote timeouts require checking that receipt and the destination before retrying; remote listings may not be instantly consistent. Never delete a valid remote artifact to make a rerun succeed.

## 1 Set up on the runner's computer

The runner needs access to the shared GitHub repository and Drive folder. Obtain this handover's code in the repository at the paths listed below. It has only been saved locally in Jimmy's checkout so far; copying the files is not the same as a GitHub publication.

From repository root in PowerShell, **the runner**, not Codex, executes:

```powershell
py -3.12 -m venv .venv-collector
.\.venv-collector\Scripts\python.exe -m pip install -r experiments/jimmy/yahoo_minute_collector/requirements.txt
# Keep the virtual environment outside Git tracking (or use an external directory).
.\.venv-collector\Scripts\python.exe -m pip freeze > data/collector-environment-lock.txt
```

Create the ignored `data` directory before the freeze command if it does not exist. The root ignore file does not currently ignore `.venv-collector`; add `.venv-collector/` to your LOCAL `.git/info/exclude` before creating it, or create the environment outside the repository. Never `git add .` when credentials or environments are nearby. Do not use another contributor's data or install into their environment.

Copy config.example.json to a private local JSON path, for example under your user profile outside the repository. Set the desired shared Drive folder ID, repository, pre-created dedicated branch and output directory. Use the folder ID from its URL, not the whole URL. Relative output paths resolve against repository root when using the supplied launcher. The first local-only collection still requires valid destination settings in the config, although it does not contact those destinations.

## 2 Authorise the two destinations

### GitHub

Ask a repository maintainer to create `data/yahoo-sp500-minute` from main, using GitHub's branch selector. Do this explicitly once; the collector will not create it. Use a fine-grained personal access token restricted to this repository with **Contents: read and write**. Branch protection/organisation approval may still block writes. The token must belong to the person running the job, with actual repository access.

Save it through Windows **Edit environment variables for your account** as `SP500_GITHUB_TOKEN`. Do not paste it into chat, commands stored in shell history, config files, README files or Git. GitHub's raw-data redistribution terms must be reviewed by the operator before enabling publication; educational use does not itself grant redistribution permission. If publication is not permitted, run collection without `--publish`.

### Google Drive

In a Google Cloud project, enable the Google Drive API; configure the OAuth consent screen and create an **OAuth client ID of type Desktop app**. Download the client JSON to a private directory outside the repository. The Google account signing in must have editor access to the chosen folder.

Save two additional Windows user variables:

- `SP500_GOOGLE_CLIENT_FILE`: absolute path to that private OAuth client JSON.
- `SP500_DRIVE_TOKEN_FILE`: absolute path for a private token JSON to be created outside the repository.

This prototype requests the full `drive` scope so it can find and upload into an existing arbitrary shared folder. Google will show that permission at sign-in; review it. It is broader than drive.file and may require Google/organisation approval. A Picker-based drive.file integration would be a future narrower-scope implementation, not an implemented feature. Do not grant access to someone else's account or embed credentials in data bundles.

Open a NEW terminal to load the saved user variables, then perform one interactive login:

```powershell
.\.venv-collector\Scripts\python.exe -m src.contributors.jimmy.jimmy_sp500_yahoo_minute_collector --config "ABSOLUTE_PRIVATE_CONFIG_PATH" drive-login
```

The browser asks the runner to sign in and consent. Subsequent uploads refresh that runner's token when possible. Never send token/client JSON to GitHub/Drive. External OAuth apps left in Testing mode can have short-lived refresh credentials; configure a permitted appropriate consent/publishing status with the administrator, or plan to reauthorise. No unattended job should open a login browser automatically. The script fails instead when login is needed.

## 3 Manually review and test before scheduling

The following commands are instructions for the runner; they have NOT been executed here.

```powershell
# Collection only: no GitHub or Drive upload.
.\.venv-collector\Scripts\python.exe -m src.contributors.jimmy.jimmy_sp500_yahoo_minute_collector --config "ABSOLUTE_PRIVATE_CONFIG_PATH" collect
```

Inspect the returned date and saved quality/manifest. A normal full session has about 390 one-minute intervals; half days differ, and timestamp labels may include an exact close row. Verify the symbol, dates, timezone/DST, missing minutes, terminal timestamp and daily-close discrepancy. No fixed maximum discrepancy has been scientifically established by this prototype; a human must investigate material differences. Do not declare official-close accuracy or source publication timing from this check.

Then test both destinations using the SAME saved folder, after reviewing the ZIP contents:

```powershell
.\.venv-collector\Scripts\python.exe -m src.contributors.jimmy.jimmy_sp500_yahoo_minute_collector --config "ABSOLUTE_PRIVATE_CONFIG_PATH" upload "ABSOLUTE_OUTPUT_ROOT\YYYY-MM-DD"
```

Check upload_receipt.json: both destinations must be verified. Open both remote files and check their names/dates. Test an upload-only rerun and confirm it reuses identical remote objects rather than duplicating them. Do not add `--allow-gaps` casually: the normal collector preserves incomplete attempts and refuses to seal/publish them. If reviewed gaps are acceptable, start a fresh output root and deliberately use that option, leaving the original failed evidence intact. An incomplete local session folder is never silently overwritten.

For a recent missing session, use `collect --date YYYY-MM-DD` after reviewing availability; add `--publish` only once collection/upload testing is satisfactory. Long gaps outside the recent retention window are reported, not reconstructed or backfilled with invented observations.

## 4 Schedule automatic collection and uploads without AI tokens

Use **Windows Task Scheduler**, not a once-per-minute Codex automation. A daily batch retrieves minute-resolution bars without 390 AI wakeups. The computer needs internet access and must be on; Codex and Workspace do not need to be running for this standalone Python job.

Create a task owned by the same Windows user who authorised Google. Initially use “Run only when user is logged on” to simplify credential access, then test other logon modes deliberately. Suggested trigger: every weekday at **23:15 Europe/London**. This leaves margin after the normal US close across the brief US/UK DST mismatch; the code also enforces close plus one hour. On holidays or an already collected session, it reuses the existing day and reconciles uploads. “Run as soon as possible after a scheduled start is missed” helps, but does not recover data beyond Yahoo's retention window. Set “Do not start a new instance” so two jobs cannot race.

Action: start `powershell.exe` with arguments below, substituting real absolute paths. Use the script normally under your organisation's execution policy; do not disable security policy to make it run.

```text
-NoProfile -NonInteractive -File "REPO_ROOT\experiments\jimmy\yahoo_minute_collector\run_daily.ps1" -RepoRoot "REPO_ROOT" -PythonPath "ABSOLUTE_PYTHON_EXE" -ConfigPath "ABSOLUTE_PRIVATE_CONFIG_PATH"
```

Set “Start in” to the repository root. The launcher loads the three named Windows user variables without printing them, runs `collect --publish` and propagates its exit code. A nonzero result needs review; zero is not a promise that Yahoo provided an official or revision-free price. Inspect local receipts and task history. Avoid aggressive automatic retries when rate-limited. Upload-only retries use the saved collection, not another Yahoo request. If a day was entirely missed, explicitly collect it while recent history remains available.

## Limits and review priorities

This code is an untested prototype. Authentication, exact package versions, Yahoo minute entitlement/retention, proxy/firewall behaviour, task scheduling, Google token refresh and repository/Drive permissions must be verified on the runner's machine. Yahoo is unofficial and can throttle/refuse/change endpoints. No paid Yahoo key is used. There is no guarantee of continuous history, no verified historical publication times and no claim that one-minute inputs improve forecasts. The script performs no modelling, source repair, automatic coursework submission or final-model decision.

GitHub publication goes to the explicit dedicated branch; normal review/PR policy still governs any later merge. Uploading market data can grow repository history; review size and source permissions before enabling it. Data should instead stay local or in the authorised Drive folder if repository owners do not approve automatic data commits. Remove/revoke tokens through the providers when access is no longer needed.

Primary references used while writing (3 November 2026): [yfinance history](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.history.html), [yfinance scope and disclaimer](https://ranaroussi.github.io/yfinance/), [maintainer minute-window tests](https://github.com/ranaroussi/yfinance/blob/main/tests/test_price_repair.py), [GitHub create/update contents API](https://docs.github.com/en/rest/repos/contents#create-or-update-file-contents), [Google desktop OAuth](https://developers.google.com/identity/protocols/oauth2/native-app), [Drive uploads](https://developers.google.com/workspace/drive/api/guides/manage-uploads).
