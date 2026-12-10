# Jimmy: combined first-80% S&P development retest, r05

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Explicitly authorised training-plus-validation development research. Final 20% test remains closed; no publication or model/group approval.

## Scope and inspected evidence

Jimmy asked to retest on training and validation combined and then instructed execution. This supersedes the earlier closed-validation restriction only for those two partitions in this run. Original partitions and their access flags are preserved; no validation is renamed training to bypass Agent 2's loader. A separate explicitly scoped development reader permits only the original training and validation paths and refuses final-test paths before file access.

Consulted PROJECT_STATE.md, original split metadata, training configuration, the frozen-validation evaluator and [r02 validation record](2026-11-02-jimmy-sp500-exploratory-validation-r02.md). Context also includes [r03 factor/policy comparisons](2026-11-02-jimmy-sp500-factor-policy-training-r03.md) and [r04 tail diagnosis](2026-11-02-jimmy-sp500-tail-diagnostics-r04.md). This preserves the Agent 1 teammate's original Yahoo acquisition attribution and Jimmy's modelling ownership. No contributor finding is promoted to consensus.

## Fixed method and inputs

Combined 3,382 observations (approximately the first 80% under original floor cutpoints), 2010-01-04–2023-06-09 inclusive. Original training: 2,536 rows, CSV SHA256 `25f51c79717d4886c1d1769f416766441a04e5dae96bef36492a35c0ec113621`. Original validation: 846 rows, CSV SHA256 `52859ad4cc0f37beec0e80c01c7614fee6f042cd14bd6ea00db557b6deaf8d50`. Protocol preserves both manifest hashes and exact bounds. Identity, hashes, numeric/calendar quality, chronological uniqueness and partition bounds checked before forecasting.

Five-session fractional momentum P[t]/P[t-5]-1; Ridge alpha=1 with training-fitted scaling and unpenalised intercept; unchanged-price benchmark. Friday noon UTC origins target following-Friday official price-index closes. Availability remains assumed one hour after XNYS session close. Expanding weekly refitting uses earlier labels only when matured by each origin. Initial minimum is 52 matured examples, scoring from 2015-01-02 onward. No additional factor, hyperparameter or policy search.

This is a chronological walk-forward evaluation within a now-combined development sample, not fitting on all 80% then predicting those same rows. Former validation labels may enter later fits only after assumed release. All target closes must remain within combined coverage; final-test labels are not borrowed. No derived dataset is falsely labelled pristine training or independent validation.

## Results

424 paired origins, 2015-01-02–2023-06-02; zero model failures, 24 excluded candidate origins retained with reasons. Full audit records matured-label times and fitted states.

| Metric | Unchanged price | Ridge |
|---|---:|---:|
| MAPE % | 1.790335 | 1.771767 |
| Maximum APE % | 14.183440 | 14.516581 |
| RMSE, index points | 82.051071 | 82.205343 |

Ridge improves mean APE by approximately 0.018568 percentage points, but worsens RMSE and maximum APE. Seeded 2,000-resample circular-block bootstrap, block size 8 origins, yields 95% paired APE-difference interval (Ridge minus unchanged) [-0.045263, +0.010172] percentage points. Zero remains inside: no dependable advantage established. Bootstrap assumptions do not repair timing uncertainty or repeated research exposure.

Yearly Ridge MAPE is worse in 2015, 2016, 2020 and 2022; better in 2017, 2018, 2019, 2021 and the partial 2023 slice. Annual sample sizes are 48, 52, 51, 51, 51, 48, 51, 51 and 21 respectively. Overall averages conceal uneven performance. The combined run includes one boundary-crossing training-to-former-validation target previously excluded under the separate training-only protocol; it is now eligible within the expressly authorised development sample. Do not expect pooled counts to equal simple addition of previous runs with different policies/boundaries.

## Reproduction and software verification

Code: `src/contributors/jimmy/jimmy_sp500_combined80_walkforward.py`; SHA256 `36df549962bdab434d7cdfb6ca58392904d95b05f7d1d7096a98c343497e1aed`. Branch `research/jimmy-sp500-exploratory-validation`; baseline immutable commit `278255703355b8aeaf68ef548c14540c6cf06094`. Existing uncommitted work preserved; shared agent code unchanged.

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_combined80_walkforward --output data/research/jimmy/2026-11-02-sp500-combined80-walkforward-r05
python -m pytest -q tests/agent2/test_jimmy_sp500_combined80.py tests/agent2/test_jimmy_sp500_factor_policy.py --basetemp .tmp/sp500-combined80-tests-r05
```

Both commands completed successfully in existing Python 3.12 research environment. Four synthetic tests passed, 301 existing timedelta deprecation warnings. Tests verify final-test access refusal before filesystem reads, disguised test paths refused, frozen-state isolation and matured-label refitting. Actual run additionally asserts identical benchmark/model origins and target/fit-label boundaries. No full-suite run is claimed for this isolated contributor addition.

Output directory contains `protocol.json` saved before data access, exact `config.json`, `predictions.csv`, `results.json` with quality, yearly metrics, exclusions and fit audit, plus SHA256 inventory. Original frozen inputs plus code support offline reproduction without live AI/API access. Use a distinct output run ID; output overwrite refused. No new network request or paid service.

## Limitations and next steps

Combining exposed training/validation makes this development research, not independent validation. Current Yahoo history may contain revisions; historical publication/finalisation remains unverified. As-of checks rely on the explicit one-hour assumption. Weekly horizon errors and overlapping fitting samples may be dependent. No statistical certainty, leakage-free claim or live forecast follows.

Next: review the small average gain against worse severe errors and instability before deciding a model policy. Unchanged price remains a defensible comparator/fallback; no automatic Ridge adoption. Opening final test requires a separately agreed frozen model/protocol and explicit permission; this request does not authorise it. Agent 3 not executed, no approval fabricated.

Useful negative evidence prepared for possible GitHub peer review: this note, driver, synthetic tests and permitted reproducibility metadata. Downloaded datasets and machine-specific logs excluded by default. Everything local and unpublished; no push, PR, shared-index edit or Drive change without explicit consent.
