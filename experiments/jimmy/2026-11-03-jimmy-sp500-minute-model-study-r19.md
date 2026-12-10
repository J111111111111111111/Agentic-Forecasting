# Jimmy: minute-proxy versus daily S&P model replication, r19

Author: Jimmy, assisted by local Codex. 3 November 2026. Exploratory local research, not group adoption, independent holdout evidence or a submitted forecast. Branch `codex/jimmy-minute-model-comparison-r19`, immutable baseline `278255703355b8aeaf68ef548c14540c6cf06094`. Contributor additions are uncommitted; exact executed source hashes are frozen in the protocol. Original tracked/untracked work, inputs, competing results and live configurations are preserved.

## Finding

The minute archive does **not demonstrate better forecasting than the daily source**. Matching dates, histories, settings and origins makes their results close. Original Ridge final-stage MAPE is 1.599891% on minute-derived targets versus 1.594599% on Yahoo targets. Scoring the minute-input forecast against the *same Yahoo target* gives 1.596307%: an input-source effect of +0.001708 percentage points, with the remaining +0.003584 points attributable to changing the target. Yahoo is unofficial current history, not independent official truth.

Model differences are larger than source differences, but unstable. The frozen momentum-plus-volatility variant has lower average errors in all three new stages, yet worse training maximum APE (13.694175% versus unchanged 12.204255%). No candidate passes both lower-MAPE and no-worse-maximum descriptive criteria in **every** stage. These findings supplement Jimmy's earlier negative results and do not select a winner.

## Prior work actually inspected and attribution

Read root instructions, PROJECT_STATE, README component map, Agent2 instructions/implementation note and Methods Library README; the Agent 1 teammate's [acquisition record](../teammate_agent1/2026-10-25-teammate-agent1-agent1-acquisition-r01.md), exact shared CSV/manifest and quality metadata; Jimmy's original [momentum experiment](2026-10-27-jimmy-sp500-momentum-training-r01.md), [replication](2026-11-01-jimmy-sp500-ridge-research-r01.md), [r03](2026-11-02-jimmy-sp500-factor-policy-training-r03.md), [r04](2026-11-02-jimmy-sp500-tail-diagnostics-r04.md), [r09](2026-11-02-jimmy-sp500-recent-weighted-ridge-r09.md), [r12](2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12.md), [r15](2026-11-03-jimmy-sp500-bounded-research-r15.md), [r16/r17](2026-11-03-jimmy-sp500-bounded-search-results-r16-r17.md), and [r18](2026-11-03-jimmy-sp500-minute-daily-source-comparison-r18.md). Inspected underlying contributor factor/policy, tail, weighted, robust and source-comparison code; Agent2 factor, example builder, maturity, regressors and metrics code. Read r18 summary and independent parser checks and re-extracted both proxies directly from the original ZIP. No old protected CSVs or old outcome bundles were opened. Earlier aggregate results quoted here come from the expressly requested notes, not fresh old-holdout evaluation.

Acquisition credit remains the Agent 1 teammate's; forecasting hypotheses and this study belong to Jimmy. PROJECT_STATE is a navigation index, not group consensus. R03's longer-history modest mean gains accompanied worse tails; r04 shrinkage failed severe-error gates; r09 recency weighting failed later average-error gates; r12 changed loss rankings but failed its validation gates; all r16/r17 candidates failed their worst-error gate and stronger-alpha improvement was negligible. Those samples/settings differ and are contextual rather than controlled comparators.

the Agent 1 teammate's MAPE drift is mentioned in r12 with immutable commit `65d3e69990e96707c38a3c257960ee12ae512265`; its exact implementation/input/full results are unavailable in this local checkout. No reconstruction or comparative performance claim is invented for that separate contributor. Catalogue ARIMA/boosting/neural topics are not implemented S&P variants. No unpublished outside project or shared Drive record was assumed inspected.

## Frozen inputs, extraction and new partitions

Input ZIP `shared_data/2026-11-03-jimmy-user-supplied-minute-indices/1分钟.zip`, SHA256 `2cbb8f3cd9c2ac904a9166d066d41c0b127a6babe45d85e67b1e140c46c99ed5`; Yahoo ^GSPC daily Close `shared_data/2026-10-25/sp500_price/data.csv`, SHA256 `e8322aea157372772543ed82d4bfd52b8a67ba334b992fe4dd96effe7a96e667`. Both hashes verified. These are price-index points, never ETFs/total-return series. No Bitcoin or other ZIP instruments were read as modelling inputs.

Before numerical extraction/scoring, froze protocol, candidates, code/environment hashes and new boundaries using SPX-file metadata. Primary extraction: assume Asia/Shanghai timestamps, take final Close within inclusive XNYS open/close. Fixed sensitivity: final Close strictly before session close. Require selected timestamp no more than one minute before close; all extracted dates pass. Neither value is certified official. Postclose rows are excluded by rule rather than selected to match Yahoo. Independent standard-library CSV extraction matched pandas for all 1,422 source/day selections.

The archive has 711 SPX session files. 2 March 2026 lacks SPX; no fill occurs. Seven other days retain 94 missing start-labelled minute stamps. Partial intraday days remain eligible for daily terminal-price factors because the terminal row passes the declared check; this does not make them eligible for an intraday-path study. Agent2 calendar ordinals reject lookbacks crossing the missing whole session. No volume factor is used: zeros dominate 2024/25 and its later convention is unknown.

| New partition | Session dates inclusive | SPX rows |
|---|---|---:|
| First60 training | 2024-01-02–2025-09-12 | 426 |
| Next20 validation | 2025-09-15–2026-04-09 | 142 |
| Final20 test | 2026-04-10–2026-11-02 | 143 |

Cuts are floor(.6×711), floor(.8×711), 711. Date-sequence hashes are in protocol.json; all nine source/partition CSV hashes in inputs.json. Yahoo is masked to the same SPX dates and starts in January 2024, rather than borrowing its 2010-onward history. Its final six missing comparison dates remain unavailable, without downloads. Thus the controlled final-stage targets end 23 October, not 2 November; the extra minute days are frozen but cannot support a matched-source comparison. Previously inspected dates remain exposed. These are fresh computations and partitions, not fresh/unseen history.

## Model mapping and unchanged staged method

Code: [study runner](../../src/contributors/jimmy/jimmy_sp500_minute_model_study.py), [independent audit](../../src/contributors/jimmy/jimmy_sp500_minute_study_audit.py), [boundary/software tests](../../tests/agent2/test_jimmy_sp500_minute_model_study.py). No shared agent code was modified. Imported robust solvers from r12 and weighted Ridge from r09 preserve implementation attribution and hashes; importing those modules does not invoke their old dataset loaders.

All origins are Friday12UTC. Target is the following Friday XNYS close, seven calendar days later, with exchange DST/early-close calendar. Holiday targets are excluded, never shifted to the fifth trading session. Ordinary base is Thursday close; a Friday holiday can still be a decision date. Targets, rather than origin dates, assign evaluation stages; the final-stage first origin is 3 April2026, with its 10 April target inside final20. Earlier as-of prices supply features without updating states. Validation origins must also follow the training freeze. Targets crossing a stage's far boundary are excluded.

Assume each daily observation available one hour after XNYS close, never call this verified publication. Fitting uses only earlier origins with matured labels; scaling/intercepts fit on those labels. Momentum5/20 is P_latest/P_L-sessions-earlier−1. Volatility20 is sample SD of 20 daily log returns, ddof1, unannualised. Training weekly-refits models; r03 frozen variants instead freeze at their first eligible minimum52 origin. Those initial freeze dates differ by factor history: m5 uses52 labels through17 January2025; m20/vol uses52 through7 February2025. This timing/estimation difference is part of the policy sensitivity, not a pure factor-only causal comparison.

At training end save states once; both later stages reuse those exact states. No validation fitting, tuning, combined80 evaluation or80% refit. Refit-family training-end states use84 m5 labels or81 longer-lookback labels. Native training evaluation has31 m5 origins,28 longer-lookback origins and57 two-year minimum26 origins; the main table restricts all to28. Later matched samples have24 validation and27 test origins. Native eligibility outputs are retained separately, never compared as if identically sampled. Within each factor, source controls have identical histories and eligible information; different factor definitions can have different valid fitting examples.

| Existing implementation | r19 counterpart and qualification |
|---|---|
| r01/r16 unchanged, OLS, Ridge1 | no_change, ols, ridge; same loss and minimum52 |
| r01 rolling OLS/Ridge156 | explicit aliases of expanding predictions here: only84 labels, so cap never binds |
| r16 stronger Ridge10 | ridge_alpha10; fixed alpha10, no search |
| r12 MAPE-weighted LAD | mape_lad: sum abs(y−a−bz)/(1+y), one factor; existing gap/bracket tolerances |
| r12 fixed Huber and penalty control | huber1/huber0; delta=.01 return, penalty alpha1/0, existing convergence checks |
| r03 momentum5/20 frozen/refit | ridge_m5_frozen, ridge, ridge_m20_frozen/refit |
| r03/r17 momentum5+volatility20 | ridge_m5v20_frozen/refit; r17 refit duplicates r03 method, not another model |
| r04 50% adjustment | ridge_m5_frozen_shrink50; fixed half of original frozen adjustment |
| r09 uniform two-year, 91/182-day weights | ridge_uniform2y, ridge_weighted91/182; minimum26 retained, at-most2-calendar-year origin window |
| r05/r06/r07 frozen/refit evaluation wrappers | map to same model families; old80% refit policy explicitly unsupported by this user's new strict protocol |
| r13/r14 scheduled execution | inference wrappers, not extra fitted families; live settings untouched |

Eighteen configured variants map to15 numerically distinct forecast streams: rolling OLS/Ridge and uniform2y duplicate expanding counterparts on the controlled sample, independently verified. The two-year fit window is nonbinding at the September2025 freeze. Uniform2y's earlier native training start remains a distinct evaluation sensitivity. This is **not** the original r09 501-row October2024–October2026 cohort or a recreation of its80% refit. Exact old2015 warmup/156-label binding sensitivities are infeasible with2024-only history; minimums were not reduced. At freeze, recency effective n is34.89 (91days),59.32 (182days), versus84 uniform. More aggressive recency risks estimation noise.

## Matched results

MAPE percentages, same origins per stage. Primary minute proxy versus old Yahoo source rebuilt under the new protocol; historical long-run MAPEs are not substituted.

| Model (aliases collapsed) | Training minute / daily | Validation minute / daily | Final20 minute / daily | Final20 minute maxAPE |
|---|---:|---:|---:|---:|
| Unchanged | 2.0588 / 2.0590 | 1.2778 / 1.2801 | 1.6544 / 1.6486 | 4.2270 |
| OLS (+rolling156) | 2.1081 / 2.1083 | 1.2477 / 1.2444 | 1.5999 / 1.5946 | 4.2278 |
| Ridge1 (+rolling156, uniform2y) | 2.1076 / 2.1077 | 1.2481 / 1.2448 | 1.5999 / 1.5946 | 4.2230 |
| Ridge10 | 2.1036 / 2.1038 | 1.2509 / 1.2476 | 1.5995 / 1.5942 | 4.1846 |
| MAPE LAD | 2.1540 / 2.1539 | 1.2612 / 1.2589 | 1.6485 / 1.6361 | 4.6227 |
| Huber1 | 2.1123 / 2.1125 | 1.3298 / 1.3265 | 1.6027 / 1.5899 | 4.0720 |
| Huber0 | 2.1141 / 2.1143 | 1.3284 / 1.3251 | 1.6052 / 1.5924 | 4.0961 |
| Momentum5 frozen | 2.0136 / 2.0138 | 1.2873 / 1.2841 | 1.6091 / 1.5964 | 4.2847 |
| Momentum20 refit | 2.1414 / 2.1416 | 1.2625 / 1.2622 | 1.5994 / 1.5940 | 3.8461 |
| Momentum20 frozen | 2.0550 / 2.0553 | 1.2956 / 1.2920 | 1.5916 / 1.5814 | 3.6587 |
| Momentum5+vol20 refit | 2.2790 / 2.2788 | 1.1713 / 1.1709 | 1.5554 / 1.5485 | 4.0572 |
| Momentum5+vol20 frozen | 1.8914 / 1.8918 | 1.1798 / 1.1782 | 1.4958 / 1.4879 | 3.7565 |
| Momentum5 frozen shrink50 | 2.0277 / 2.0278 | 1.2133 / 1.2117 | 1.6115 / 1.6062 | 4.2559 |
| Recency91 | 2.2064 / 2.2065 | 1.2432 / 1.2401 | 1.5998 / 1.5946 | 4.3360 |
| Recency182 | 2.1592 / 2.1593 | 1.2301 / 1.2269 | 1.6044 / 1.5992 | 4.2989 |

Stronger alpha changes final MAPE versus Ridge1 by only−0.000356 percentage points and slightly worsens validation. Recency91/182 have worse final maximum errors than unchanged. LAD's small final mean improvement accompanies worse maximum and RMSE. OLS, frozen m5 and shrink50 also fail final maximum criterion. All criteria failures remain failures; later gains do not erase training failures. No significance/selection-adjusted skill claim is made.

| Primary minute final20 | RMSE points | p95APE% | Worst-decile meanAPE% | Mean capped marks /50 |
|---|---:|---:|---:|---:|
| Unchanged | 143.0532 | 3.9108 | 3.9316 | 41.7280 |
| Ridge1 | 141.6977 | 3.5454 | 3.7058 | 42.0005 |
| LAD | 146.4924 | 3.4512 | 3.8028 | 41.7574 |
| Huber1 | 143.0081 | 3.3076 | 3.5014 | 41.9867 |
| Frozen momentum5+vol20 | 134.4304 | 3.4247 | 3.4249 | 42.5208 |

All model/source full metrics, years and chronological thirds are retained in each results.json and comparison.csv. Final-stage chronological thirds (9 origins each) give unchanged MAPEs2.1338/1.7878/1.0415, Ridge1 1.9850/1.8550/0.9597 and frozen momentum+volatility1.7285/1.8645/0.8945. Both regressions lose the middle third. Nine weekly errors cannot establish regime robustness.

## Separating source effects and target effects

All methods also scored against a single common Yahoo target, with source-specific inputs/training labels. This controls target definition but is not an independent official reference. The full decomposition is in source_effects.csv.

| Original Ridge | Native minute target MAPE | Minute inputs, common Yahoo target | Yahoo inputs and target |
|---|---:|---:|---:|
| Training | 2.107596 | 2.107777 | 2.107735 |
| Validation | 1.248058 | 1.243134 | 1.244761 |
| Final20 | 1.599891 | 1.596307 | 1.594599 |

Across all18 configured variants, common-target input effects range−0.000151..+0.000384 percentage points in training,−0.003263..−0.001294 validation, and+0.001674..+0.003322 final20. The input effect changes sign: no stable superiority. Final forecast absolute source differences average0.645–1.307 index points depending on model. Changing target accounts for another+0.003580..+0.009894 final-stage MAPE points. Source discrepancies must not be mistaken for model skill.

The preregistered strictly-preclose sensitivity gives original Ridge MAPE2.105981/1.247731/1.599361; primary2.107596/1.248058/1.599891. LAD is more sensitive during training (2.197396 versus2.154042), illustrating nonsmooth fit sensitivity to small inputs. No extraction or model is switched after results. Daily aggregation uses none of the archive's potential intraday information beyond terminal prices; this study therefore cannot conclude that genuinely intraday factors are useless. That would be a separate hypothesis and protocol.

## Verification, reproduction, limitations and next action

Actual software checks: five new boundary/arithmetic tests passed before scoring; Agent1/Agent2 offline suites107 passed,12 optional skipped. Nine NumPy dataframe-splitting future warnings observed; no provider/live tests. Five new tests cover minimum52 enforcement, maturity/rolling/calendar-year bounds, shrinkage arithmetic, stage guard before data access and validation no-fit behaviour. Independent artifact audit verified all stage inventories and all4,626 saved native-eligibility forecasts using50-digit Decimal arithmetic within1e−8 points, recomputed MAPEs, checked identical matched origins, unchanged-price equality, alias equality and exact heldout training-state reuse. Zero solver/execution failures; insufficient-label/calendar/target exclusions retained. No source, setting or model code repair after validation/test access.

The coursework DOCX hash matched `b7eca4883be850fdd4c5604b5f5ea4d8828d87cc16d3cdc7d2468ea8c996e5be`. Read its accuracy section: APE=100abs(F−A)/A; marks=max(0,50−5APE), with final score rounded to two decimals. Descriptive historical mean unrounded capped marks are not grade predictions. Initial extraction output hit Windows Unicode stdout encoding; rerunning read-only with UTF8 succeeded. Local branch creation initially hit sandbox .git write denial; authorised escalation succeeded. Neither affected source data or modelling protocol.

Run root: `data/research/jimmy/2026-11-03-jimmy-sp500-minute-model-study-r19/`. Contains frozen protocol/hash, exact input partitions/hashes, source quality/missing-file evidence, stage access/completion seals, predictions including fitting-state identifiers, full fitting histories/end states, all exclusions/failures, matched/native/common-target metrics, comparison/source-effect tables, descriptive gates and independent audit. Supplementary evidence pins notes, tests, audit code and output hashes. No raw dataset default publication.

Reproduce offline using the recorded existing Python3.12.14 environment (NumPy2.5.4, pandas2.3.3, exchange-calendars4.13.2), packages only; no separate Model2 data, installs, paid API or live AI required. Use a new root/run identifier; existing paths refuse overwrite:

```powershell
python -m pytest -q tests/agent2 tests/agent1 --basetemp .tmp/NEW_TEST_DIRECTORY -W ignore::DeprecationWarning
python -m src.contributors.jimmy.jimmy_sp500_minute_model_study prepare --root data/research/jimmy/NEW_RUN
python -m src.contributors.jimmy.jimmy_sp500_minute_model_study training --root data/research/jimmy/NEW_RUN
python -m src.contributors.jimmy.jimmy_sp500_minute_model_study validation --root data/research/jimmy/NEW_RUN
python -m src.contributors.jimmy.jimmy_sp500_minute_model_study test --root data/research/jimmy/NEW_RUN
python -m src.contributors.jimmy.jimmy_sp500_minute_study_audit data/research/jimmy/NEW_RUN
```

The supplied ZIP is not supported by Agent1's approved live provider adapters; actual source retrieval is unnecessary. This contributor parser handles the user-authorised local source, while modelling/calculations reuse Agent2. Agent3 is not run: research fitting belongs to Agent2, and no exact model/group approval or verified inference inputs exists. No new Agent implementation or live candidate is added.

Provider/timezone/bar-labelling/publication/revision provenance remains unverified for the ZIP. Yahoo current history likewise lacks verified historical vintages/publication. Frozen extraction and assumed lags cannot fix that. Dates were already exposed; small samples, repeated specifications, differing freeze dates, label overlap, nonsmooth loss and period instability restrict interpretation. No genuinely independent holdout or confidence claim. Frozen state hashes detect edits, not authenticate provider truth. Submitted-forecast cutoff remains13 November2026 12UTC and target20 November2026 21UTC; no forecast for that event was issued.

Next: obtain source definitions and prospective evidence; consider an independently declared intraday-factor study only if economically justified. Preserve the negative source-improvement result and model/tail disagreements for peer review. Prepared publication draft: this attributed note, new code/tests and aggregate comparison/provenance evidence, proposed for a scoped GitHub PR after explicit consent; raw datasets, machine-specific paths and other contributor text excluded. No push, PR, shared index, Drive edit or automation update occurred. Existing permission for the same model-log document was inspected; this run leaves it unchanged and retains findings locally for review.
