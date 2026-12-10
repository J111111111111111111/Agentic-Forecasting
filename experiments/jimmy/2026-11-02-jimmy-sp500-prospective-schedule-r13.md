# Jimmy: weekday prospective S&P research forecasts, r13

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Local scheduled research, not final model choice, group approval or submitted forecast. No GitHub/Drive publication requested for this new workflow.

## Request, scope and schedule

Jimmy asked to keep models forecasting tomorrow and one week ahead, selected every weekday after US close and inclusion of recency-weighted Ridge variants. Schedule: 22:15 Europe/London, Monday–Friday, local thread heartbeat `weekday-s-p-research-forecasts`. Skip exchange holidays. Six candidates: unchanged price, original Ridge alpha1, percentage-weighted absolute regression, fixed-scale Huber alpha1, two-year Ridge with 91-/182-day exponential half-lives. No Bitcoin work or trading.

Separate coefficient-policy preference question remained unanswered while work proceeded. After reasonable opportunity, the stated default was fixed candidate settings with refitting on latest completed observations; this falls within the requested ongoing research operation, not final model selection. Optional `--fit-policy frozen80` instead retains historical development states if Jimmy requests it. Daily prospective refitting is distinct from the earlier staged historical comparison and must never be presented as independent validation on recycled data.

The two horizons are different from the previous Friday-noon-to-next-Friday model: origin is after the completed close, target either the next exchange-session close or the close on/before the date seven calendar days later. Market-holiday seven-day targets are shifted to the previous exchange session and explicitly labelled. Historical after-close origins use close+75minutes; availability is assumed close+one hour. London22:15 remains after the US close including normal daylight-saving differences. Models must be refitted to these target definitions; old weekly coefficients are not silently applied to next-day prices.

## Required methodological sequence completed

Code `src/contributors/jimmy/jimmy_sp500_prospective_forecasts.py`. Reuses the previously inspected shared acquisition/quality interfaces, contributor absolute/Huber solver and weighted Ridge helper. PROJECT_STATE.md, root/component instructions, README registry, actual Agent1 CLI and existing model contracts were inspected. Original Yahoo acquisition component is the Agent 1 teammate's; candidate setup and scheduled workflow are Jimmy's. Existing research and alternatives preserved.

Setup root `data/prospective/jimmy/sp500-daily-research-v1/setup`:

1. Fit next-session and seven-day candidates on original first60% only (2010-01-04–2020-01-30), save training states.
2. Only afterward access original validation20%, score frozen training states separately; no tuning/settings selection.
3. Save validation results, then unchanged-settings first80% refit (ending2023-06-09). Original final-test files never opened by this setup.

This is horizon-specific calibration with fixed settings, not a repeated search for a winner. Historical periods have already been examined elsewhere. Validation has 845 next-session and841 seven-calendar-day daily origins, unlike previous weekly167-origin studies. Absolute MAPEs across these different samples/horizons are not directly comparable. All stage hashes are saved and independently verified; setup implementation hash matches protocol.

Daily subsequent `latest` policy fits only labels matured in the newly acquired history; weighted models use at most two calendar years of earlier forecast origins. Expanding candidates use the earlier available history. Previously held-out historical dates in that live source are already exposed; no claim of preserving an untouched test is made. This later operation is explicitly labelled prospective fitting and does not retroactively change the 60/20/20 stage records. No parameters/settings chosen from daily outcomes.

## Acquisition and checks

Actual setup-time Agent1 CLI request:

```powershell
python -m src.agent1.cli --root data/prospective/jimmy/2026-11-02-setup-source-r01 fetch sp500_price --start 2010-01-01 --end 2026-11-01 --cutoff 2026-11-02T11:31:00Z
```

Initial sandboxed acquisition failed after provider retries; one permission-aware retry succeeded. 4,233 observations through2026-10-30, no numeric/calendar gaps, duplicates or invalid values. Historical availability unknown for all rows; quality review remains required on timing grounds, not a newly demonstrated numerical defect. Setup source artifact `20261102T113444_a570e6cb1733` retains CSV/manifest/quality. No current-day incomplete bar used. Source is Yahoo ^GSPC index points, not an ETF.

Actual commands succeeded:

```powershell
python -m pytest -q tests/agent2/test_jimmy_sp500_prospective.py --basetemp .tmp/sp500-prospective-tests-r01
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_prospective_forecasts setup
```

Two tests passed, 228 existing timedelta deprecation warnings. Tests cover next-session/seven-day dates, weekends and the Thanksgiving holiday rule, invalid horizons and future-label isolation across all six fitted states. Setup inventory and source hash independently verified. No full-suite rerun asserted for this contributor addition. Existing Python3.12 research environment supplies packages only; unrelated Model2 data unused.

## Scheduled operation and ledger

At each due run:

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_prospective_forecasts live --fit-policy latest
```

The script requires completed setup and at least an hour after the current exchange close. Agent1 acquires current history with explicit dates and no daily cutoff filter that would discard today's already-completed bar; instead research code checks the close is completed, metadata/hash/numeric/calendar checks and that the latest session is exactly present. Publication availability is not asserted from this check. Missing/stale bars or solver failures stop forecasts and preserve failure evidence. Source receipt time and actual forecast issue time are retained without backdating.

Immutable per-run folders under `data/prospective/jimmy/sp500-daily-research-v1/runs` contain acquisition artifacts and `forecast.json` with model settings/states, horizon, issued time, baseline date/level, exact target date, prediction and source hashes. Existing forecasts are never edited. `observed_outcomes.json` records errors for previous saved predictions only when their target dates appear in completed source data, with actual-source hashes and revision caveat. No prediction intervals are invented. If no exchange session, the job skips.

First scheduled run:2026-11-02 22:15 London, expected next-session target2026-11-03 and seven-day target2026-11-09, contingent on successful acquisition. No live forecast has yet been executed or fabricated during setup. Automation creation first failed because thread destination was omitted; corrected with destination=thread and active creation succeeded, then viewed for verification.

## Limitations and next step

Yahoo current-history revisions and historical availability remain unverified; close+one hour is an assumption. New future predictions saved before outcomes can support prospective comparison, but cannot repair the historical archive. Model definitions and as-of rules stay fixed; outcomes do not automatically authorise tuning, model adoption, publishing, merging or Agent3 approval. Local app/computer availability is needed for scheduled execution; a schedule is not a continuously hosted service.

All output remains local. Runs after2026-11-13 noon UTC are follow-up research only and must never alter or supply post-cutoff inputs to the frozen coursework submission. No submitted2026-11-20 forecast created here.

Next: run at the scheduled after-close time, inspect saved predictions and then accumulate errors as actual closes arrive. Why: this provides real forward-issued comparison rather than repeatedly searching examined historical outcomes. Useful implementation/setup evidence is retained locally for optional later review/publication; the earlier r12 upload consent does not automatically extend to this new workflow.
