# S&P minute archive versus existing daily source — r18

Author: Jimmy, assisted by local Codex. Date: 3 November 2026. Source comparison only; no model fitting, forecast assessment, new partition or group decision. Branch `codex/jimmy-bounded-training-research`; baseline `278255703355b8aeaf68ef548c14540c6cf06094`. Existing contributor work and original source bytes preserved.

## Question and inputs

Does the user-supplied SPX minute archive agree with the existing S&P daily snapshot, and what timestamps/completeness limitations matter? Consulted AGENTS.md, PROJECT_STATE.md, the Agent 1 teammate's [Agent 1 acquisition record](../teammate_agent1/2026-10-25-teammate-agent1-agent1-acquisition-r01.md), the shared snapshot manifest/README, user archive inventory, actual minute CSVs and the existing frozen Yahoo daily CSV. Teammate (Agent 1) acquired the reference source; source comparison and interpretations here belong to Jimmy.

Archive: `shared_data/2026-11-03-jimmy-user-supplied-minute-indices/1分钟.zip`, SHA-256 `2cbb8f3cd9c2ac904a9166d066d41c0b127a6babe45d85e67b1e140c46c99ed5`. Reference: `shared_data/2026-10-25/sp500_price/data.csv`, Yahoo `^GSPC` daily Close, 4,228 observations, 4 January 2010–23 October 2026, SHA-256 `e8322aea157372772543ed82d4bfd52b8a67ba334b992fe4dd96effe7a96e667`. Both exact hashes were verified before reading. Yahoo current history is a comparison source, not independent official-close certification.

The user explicitly requested this source-value comparison. It reads the shared reference snapshot over dates already exposed in prior research, including dates corresponding to the historical final partition. No files under protected validation/test folders or saved outcome bundles were opened; this is not permission to evaluate models on those partitions or call them unseen. No source was updated and no live provider call was made.

## Method and observed timing

Inspected every daily nested ZIP for SPX.csv, parsed its timestamps/OHLC/volume and checked row ordering, duplicates, OHLC bounds and missing values. Used installed exchange-calendars XNYS session open/close, including DST and early closes. Compared timestamp interpretations Asia/Shanghai, UTC and America/New_York. UTC+8 puts 276,655 rows inside the named US session; the other two interpretations put none there. All 711 parsed files start at either 21:30 (495) or 22:30 (216), consistent with US opening times converted to UTC+8. This strongly supports a UTC+8 hypothesis but does not verify the original timezone or distinguish places sharing that offset.

Expected-minute checks explicitly distinguish start-labelled `[open,close)` from end-labelled `(open,close]` bars; source convention remains unverified. Compared four candidate daily values independently: final recorded close, exact session-close timestamp, final record strictly before close, and final in-session record. Do not choose the best row retrospectively for modelling. Additional after-close rows may be delayed index updates; their recording times do not establish publication times.

## Results

712 dated archives, 2 January 2024–2 November 2026. 711 SPX files parsed, 280,230 minute rows. The 2 March 2026 ZIP contains DJI.csv and NDX.csv but no SPX.csv; this is a demonstrated missing instrument file, not a parser failure or absent whole-day ZIP. Other daily archives also contain DJI, so the archive is not restricted to just SPX/NDX throughout. No parsed SPX date is a non-session. All other expected sessions over that filename span have SPX data.

705 common dates with the original daily reference, 2 January 2024–23 October 2026. Six additional SPX days extend past that frozen reference and are not compared against a newly downloaded source.

| Candidate minute-derived close | Common dates with value | Mean absolute difference, points | Maximum absolute difference, points |
|---|---:|---:|---:|
| Last recorded value | 705 | 0.247934 | 16.209961 |
| Exact session-close timestamp | 533 | 0.038539 | 0.390020 |
| Last record strictly before close | 705 | 0.827189 | 16.209961 |
| Last record within session, including close | 705 | 0.276979 | 16.209961 |

These comparison samples differ: the exact-close row is unavailable for 172 overlapping dates, so its smaller error cannot be interpreted as a controlled superiority result. Last-record values are within 0.01 points of Yahoo on 534/705 dates, within 0.1 on 549 and within 1 point on 643. Their mean absolute percentage difference is 0.0034035%, a source discrepancy measure rather than forecast accuracy. Where the exact-close row is absent, last-record mean discrepancy is 1.015863 points.

Largest discrepancy: 26 June 2026, Yahoo daily close 7,354.020020; ZIP last minute at 15:59 New York under the UTC+8 hypothesis, close 7,337.810059; signed difference -16.209961 points (about -0.2204%). No exact 16:00 row exists. This is consistent with minute-versus-official-close differences or updates, but neither explanation is demonstrated without source documentation. Other large discrepancies: 2 July 2026 (-5.610352), 18 September (-4.459961), 29 July (+4.080078) and 3 June (+3.139648), all lacking exact-close rows. Do not silently replace these values or label them corrupt solely because Yahoo differs.

No duplicate timestamps, unsorted files, missing OHLC fields or within-row OHLC-bound violations were found in the parsed SPX files. 704/711 files contain every expected minute under start labelling; 538/711 under end labelling. Under start labelling, seven days have 94 missing minute timestamps in total: 30 May 2024 (77); 27 March 2026 (2); 13 July (1); 24 July (1); 13 August (6); 14 August (6); 3 September (1). This is additional to the absent SPX file on 2 March. 3,575 rows fall outside regular session bounds under the UTC+8 hypothesis; they are retained as source rows, not automatically treated as errors.

Volume: all 99,223 SPX rows in 2024 and all 99,162 in 2025 are zero; 6,398 of 81,845 parsed 2026 rows are zero. Overall 204,783/280,230 rows (73.08%) are zero-volume. The change may reflect source/convention differences. A price index has no simple exchange-traded contract volume; do not interpret these numbers as directly comparable tradable-index volume without provider definition.

## Reproduction and checks

Code: `src/contributors/jimmy/jimmy_sp500_minute_daily_comparison.py`. Existing Python 3.12.14 research environment; pandas 2.3.3, NumPy 2.5.4, exchange-calendars 4.13.2. No installs. Output: `data/research/jimmy/2026-11-03-jimmy-sp500-minute-daily-source-comparison-r18/`, including per_day_comparison.csv, summary.json, initial checksum inventory and independent_checks.json. Original script preserves the one missing-SPX exception in failures. A separate standard-library csv parser independently reproduced all 711 final-record values to within 1e-8 points, checking the dataframe parser result. Data hashes, date uniqueness, timing alternatives and explicit partial coverage were checked. No unit-test execution is claimed for this read-only analysis.

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_minute_daily_comparison --archive shared_data/2026-11-03-jimmy-user-supplied-minute-indices/1分钟.zip --daily shared_data/2026-10-25/sp500_price/data.csv --output NEW_LOCAL_OUTPUT
```

## Interpretation and next action

The minute archive broadly tracks the daily index but is not an interchangeable daily-close replacement. It adds intraday observations and more recent dates, while losing long history and lacking provider, verified timezone, bar convention, publication/revision and volume definitions. Close agreement does not certify independent provenance or historical availability. Neither source establishes a verified point-in-time record. Source comparison does not demonstrate forecasting gains.

Keep the existing daily series for the current frozen research comparisons. Before an intraday-factor experiment, obtain source documentation, resolve the missing SPX day and minute gaps under the documented convention, predeclare session/close extraction and a new chronological protocol, and label all exposure. No missing rows were imputed and no model or partition changed. This attributable audit is worth preserving in a scoped GitHub PR if Jimmy authorises publication; raw data and findings are otherwise local except the separately authorised model-log summary.
