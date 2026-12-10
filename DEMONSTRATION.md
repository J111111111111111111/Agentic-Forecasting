# Executed demonstration — 25 October 2026

Package-layout note: the execution history below records the original `python -m src.cli` commands. Agent 1 now lives in `src/agent1/`; use `python -m src.agent1.cli` for new runs. The old CLI remains a forwarding launcher. Historical data snapshots and their hashes were not changed by this move.

## Latest: LSEG connection verified; S&P entitlement denied

The saved user environment key successfully opened a Workspace desktop session. A direct `.SPX` daily TRDPRC_1 request for 2025-01-02 to 2025-01-10 returned `TS.Interday.UserNotPermission.70112` (user lacks permission for this universe). This isolates the observed failure to data entitlement; it does not establish that every other instrument is entitled. The university Workspace administrator or LSEG support must confirm historical-pricing API access for `.SPX`.

A separate diagnostic request for `LSEG.L` succeeded. The complete Agent 1 CLI then retrieved **7 rows** and saved CSV, raw response, manifest and quality report in `data/processed/lseg_connection_check/20261025T132134_7da2d3c567c7/`. This is a connection-test dataset, not a substitute for the S&P 500. Units were explicitly labelled unverified and publication availability remains unknown. No research dataset was switched to another instrument.

The provider now distinguishes this entitlement denial from general session/retrieval failures without exposing SDK secrets. Latest offline tests: **28 passed, 3 optional live tests skipped**. This supersedes the earlier missing-key and unverified-connection status below.

## Follow-up: FRED enabled and LSEG added

The user-supplied FRED key was successfully used in a temporary process environment, without being saved in project files. Live DGS10 retrieval for 2016-01-01 through 2026-10-20 produced **2,818 rows**, including **118 missing values** retained without imputation. Artifacts are at `data/processed/us_10y_yield/20261025T130243_94dcef940021/` (CSV, manifest and quality report). Validation found no duplicates, nonfinite values, range violations or unit/frequency mismatches; four large relative moves remain flagged. Publication times remain unknown. This supersedes the initial missing-key result below.

LSEG Data Library **2.1.1** is installed and a Workspace desktop pricing adapter is registered as `lseg`. Offline tests cover actual SDK argument compatibility, date chunking, cutoff handling, missing fields/data, failed sessions, bounded transport retries, cleanup and redacted errors. The live CLI request for `sp500_price_lseg` stopped with a missing LSEG_APP_KEY error; no authenticated LSEG retrieval has been claimed. The user has university Refinitiv Workspace desktop access; they still need to set their application key and verify data entitlements. Setup is in README.md.

Latest full test result: **27 passed, 3 optional live tests skipped**. `pip check` reports no broken requirements. The original results below are retained as execution history.

Executed with the project `.venv` (Python 3.12) and versions in requirements-lock.txt. Dependency installation and Yahoo network access succeeded with sandbox escalation. The default Windows Python alias was unavailable; the bundled Python runtime bootstrapped this local environment. Sandbox tests required TEMP/TMP pointed at the workspace `.tmp` directory.

## Results

| Dataset | Requested inclusive dates | Output rows | Result |
|---|---|---:|---|
| S&P 500, Yahoo ^GSPC | 2016-01-01 to 2026-10-20 | 2,715 | Retrieved, standardised, validated and frozen |
| VIX, Yahoo ^VIX | 2015-01-01 to 2026-10-20 | 3,078 | Retrieved, standardised, validated and frozen |
| US 10-year Treasury yield, FRED DGS10 | 2016-01-01 to 2026-10-20 | — | Blocked: FRED_API_KEY absent |

Final local artifact directories (each includes data.csv, manifest.json and quality.json):

- `data/processed/sp500_price/20261025T124641_5be8b0647a88/`
- `data/processed/vix/20261025T124653_e9e1731a832b/`
- `data/frozen/sp500_price/demo-final/`
- `data/frozen/vix/demo-final/`

Raw snapshots, previous runs and request logs remain local and are excluded from Git. Checksums and exact dependency versions are recorded in manifests. Output is research data, not verified point-in-time data.

## Executed commands

Commands used `.venv/Scripts/python.exe` instead of the unavailable default Python alias:

```powershell
python -m src.cli list
python -m src.cli fetch sp500_price --start 2016-01-01 --end 2026-10-20
python -m src.cli fetch vix --start 2015-01-01 --end 2026-10-20
python -m src.cli fetch us_10y_yield --start 2016-01-01 --end 2026-10-20
python -m src.cli update sp500_price --start 2016-01-01 --end 2026-10-20
python -m src.cli update vix --start 2015-01-01 --end 2026-10-20
python -m src.cli validate sp500_price
python -m src.cli freeze sp500_price --label demo-final
python -m src.cli freeze vix --label demo-final
python -m pytest -q
```

FRED exited 1 with `Set FRED_API_KEY to use the official FRED API.` No live FRED data or artifacts were fabricated. Configure the environment variable and repeat that fetch to complete the third demonstration. Mocked tests cover its pagination, vintage parameters, missing values, credential redaction and errors.

## Validation and limitations

- Final offline test result: **17 passed, 3 skipped**. The skipped tests are explicitly opt-in live integrations. Independent live Yahoo CLI demonstrations above succeeded. `pip check` found no broken requirements; `git diff --check` passed.
- Final full-overlap Yahoo updates reported zero added rows and zero revisions. Development runs exposed CSV float-parser precision differences and a holiday-boundary calendar bug; both were fixed and covered by regression tests. Earlier immutable runs remain for inspection and should not be used as the final reports. The earlier `research-demo` frozen S&P snapshot also remains unchanged.
- S&P 500 observations span 2016-01-04 through 2026-10-20. Final checks found no duplicates, missing values, unexpected exchange-session gaps, nonfinite values or out-of-range dates.
- VIX observations span 2015-01-02 through 2026-10-20. There are 109 missing values on non-session days in the XNYS reference calendar, retained and classified separately from unexpected gaps. Two nonmissing observations fall on reference non-session dates (2026-05-25 and 2026-09-07), requiring source/calendar review. There are 75 moves above the 20% review threshold; none were deleted. No unexpected missing XNYS sessions were found.
- No publication times were verified. All rows retain unknown availability; no dataset is certified for the 13 November noon UTC cutoff. No forecast was generated.
- NumPy/pandas/calendar and yfinance timedelta deprecation warnings occurred. They did not fail tests or retrievals; the exact tested versions are recorded for reproducibility.

The README contains clean-checkout setup, all CLI options, registry/provider extension instructions and the downstream consumption contract.
