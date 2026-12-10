# Agent 1 S&P 500 source and vintage audit

Author: Jimmy, assisted by local Codex. Date: 1 November 2026. Status: completed local acquisition/source audit; useful negative result for historical point-in-time eligibility. No forecast or group decision.

## Question and scope

Can Agent 1 find an auditable S&P 500 price-index dataset through FRED and Yahoo, sufficient to replace timing-uncertain historical research inputs? Acquisition provenance/reproduction and historical point-in-time eligibility are separate criteria. This supplements the Agent 1 teammate's original Agent 1 acquisition and Jimmy's [timing-methodology review](2026-11-01-jimmy-sp500-timing-methodology-r01.md); it does not overwrite their files or make current data historically verified.

Read root/component guidance, PROJECT_STATE.md, README/component contracts, config/datasets.json and the actual Agent 1 registry/FRED/Yahoo/provider/service/storage interfaces. Local baseline remains `278255703355b8aeaf68ef548c14540c6cf06094`, branch `research/jimmy-sp500-ridge-validation`; no agent implementation changed. A new ignored registry supplied explicit dataset IDs, provider IDs, units and calendar; original registry unchanged. Only dates within the original training period were downloaded. Existing protected validation/test files and separate Model 2 data were not opened, and no model was refitted or selected.

## Actual commands and outputs

Registry: `data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/registry.json`. Yahoo entry uses ^GSPC, Close, index_points. FRED entry uses SP500, value, Index (the exact provider unit), daily XNYS calendar. These describe the price index; neither SPY nor total return was substituted. Semantic comparison does not silently change the FRED dataset's stored unit.

With the existing Python 3.12 research interpreter, repository root working directory and FRED key supplied privately from the saved user environment, ran actual Agent 1 commands:

```powershell
python -m src.agent1.cli --root data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/yahoo --registry data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/registry.json fetch sp500_price_yahoo_audit --start 2010-01-01 --end 2020-01-30 --cutoff 2020-01-31T12:00:00Z
python -m src.agent1.cli --root data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/fred_current --registry data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/registry.json fetch sp500_price_fred_audit --start 2010-01-01 --end 2020-01-30 --cutoff 2020-01-31T12:00:00Z
python -m src.agent1.cli --root data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/fred_vintage_20200130 --registry data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/registry.json fetch sp500_price_fred_audit --start 2010-01-01 --end 2020-01-30 --vintage 2020-01-30 --cutoff 2020-01-31T12:00:00Z
```

First two commands returned zero. Yahoo supplied **2,536 rows, 2010-01-04–2020-01-30**, no numeric missing values, duplicates or unexpected calendar gaps; all 2,536 publication times unknown. FRED supplied **849 rows, 2016-10-31–2020-01-30**, no numeric missing values reported; all 849 publication times unknown. FRED coverage is truncated relative to requested 2010 start, creating 1,719 absent expected sessions across the requested range. Its manifest preserves the actual bounds; do not claim complete 2010-onward FRED history.

The third command failed with the adapter's credential-safe generic FRED error. One bounded diagnostic against the same historical series-metadata endpoint returned HTTP 400 with provider explanation: **the series does not exist in ALFRED but may exist in FRED**; the API suggested using today's real-time period. Thus SP500 historical vintage retrieval through this route is unavailable. This demonstrates a series/vintage limitation; the successful current request establishes that the key worked. No repeated retries around this restriction occurred. No key or credential-bearing URL was printed/saved in audit output. Diagnostic source `.tmp/jimmy_fred_vintage_diagnostic_20261101_r01.py`; redacted result `fred_vintage_diagnostic.json` in the audit root.

Agent 1 freeze commands then succeeded for both successful provider roots, using `freeze DATASET_ID --label source-audit-r01` with the same root/registry arguments. Frozen CSV/manifest/quality copies are under each root's `data/frozen/DATASET_ID/source-audit-r01/`. Freeze means immutable saved provenance, not verified historical publication.

## Source comparison and integrity

Inspected actual data.csv, manifest.json and quality.json. CSV and raw hashes matched manifests for both outputs. Portable source-audit summary contains exact CSV/raw/manifest hashes, row counts, ranges and quality counts. Explicit audit-only inspection scripts use the new snapshots, not mutable shared latest pointers or existing evaluation data.

There are **817 common numeric dates**. Maximum absolute difference is **1.050048828125 index points**; two differences exceed 0.01 points and one exceeds 0.1. The two dates are 2018-11-29 and 2019-08-12. FRED returned 32 additional dates absent from Yahoo, corresponding to market holidays/closures in this interval, including 2018-12-05. Returned rows and values remain unchanged; no fills or silent date alignment were applied by the audit. Their cause has not been established. Do not assume that all FRED rows are genuine session closes or that either source is correct on disputed dates. Reconcile these records against source releases before any modelling. Agreement elsewhere is not evidence of historical availability or independent provenance.

Inspection script `.tmp/jimmy_sp500_source_audit_20261101_r01.py`; all source artifacts and `audit_summary.json` / `comparison_details.json` under `data/agent1-audits/jimmy/2026-11-01-sp500-source-r01/`. These are local, ignored licensed datasets. Metadata/raw reports remain unmodified. No software change was made, so no new package regression suite was necessary; performed successful live CLI retrieval/freeze, exact hash checks, row/range/quality inspection and numerical/date comparison instead. Known NumPy timedelta deprecation warnings appeared in the Yahoo dependency.

## Documentation inspected and interpretation

- [FRED SP500 series notes](https://fred.stlouisfed.org/series/SP500): sourced from S&P Dow Jones Indices LLC; daily closing price index excluding dividends; ten years of daily history and redistribution restrictions.
- [FRED real-time periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html): default is today's knowledge; YYYY-MM-DD real-time periods can represent historical knowledge when a series supports them. General API capability is not proof of availability for SP500, which the actual request rejected.
- [FRED observations endpoint](https://fred.stlouisfed.org/docs/api/fred/series_observations.html): parameter/response documentation. No credential-bearing example was executed or copied into the record.
- Agent 1 Yahoo adapter explicitly rejects vintage requests and records unknown publication timestamps; current yfinance output does not reconstruct historical as-of states. Yahoo's retrieval path is unofficial, even though requested through the existing approved adapter.

The ALFRED SP500 webpage was unavailable through the browsing tool; the actual API diagnostic, rather than a webpage assumption, supports the vintage conclusion. No claim is made that every possible licensed S&P archive lacks vintage records.

## Decision and next action

**Auditable current snapshots were acquired and frozen; neither establishes the required leakage-safe historical dataset.** Yahoo has complete requested training coverage but unknown timing/revisions. FRED has source-attributed daily closing data with limited coverage, calendar discrepancies, unknown per-row publication times and no ALFRED SP500 vintage on the tested route. A current FRED download must not be labelled historical point-in-time evidence merely because other FRED series support vintages.

Respect Jimmy's exclusion rule: do not resume selection/validation or open final test using these unresolved inputs. A further defensible route needs a licensed/archived S&P release history with availability/correction evidence, or an explicitly redesigned prospective experiment collecting immutable timestamped observations going forward. That would be a new protocol, not a retrospective repair. No market, date split or source substitution was adopted. This negative audit is worth preserving for team review; publication of its report/data has not been authorised in this request and remains local.
