# Jimmy: two-year S&P sample and recency-weighted Ridge, r09

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Individual exploratory follow-up, not group/model approval. Finalised as a research candidate for explicitly authorised GitHub and shared Drive publication; no final method selected.

## Question, authority and previous evidence

Jimmy proposed a shorter two-year sample with greater weight on recent data for a one-week forecast, confirmed latest saved coverage 2024-10-24–2026-10-23 and chronological 60/20/20, then explicitly authorised the same methodology from start to end without further permission questions. This authorises this experiment's training, validation and diagnostic test; it does not grant automatic publication or waive group responsibility.

Consulted PROJECT_STATE.md, the [published decision summary](https://github.com/J111111111111111111/Agentic-Forecasting/blob/1a53850b9d6380cf12d3fad3ebc49e2f2b8fced9/experiments/jimmy/2026-11-02-jimmy-sp500-model-decision-r08.md), original split metadata, model/backtesting/factor code and development reader. Original Yahoo acquisition is the Agent 1 teammate's; modelling and this hypothesis are Jimmy's. These dates overlap the previously opened original final test. **No new partition is an untouched independent holdout.** Relabelling them does not restore independence. Prior competing factor/policy experiments and their failures remain preserved.

## Partition created before modelling

501 daily observations selected from the saved source, preserving original CSV row bytes. Source-parent CSV SHA256 `66c31b31ecd791cdbc9c36e2a6bc915e33c7bd1bf2675265c6c9258525bed40a`; original manifest hash checked. Extraction inspected date fields only, not numerical outcomes. Chronological cumulative floor(0.6N), floor(0.8N), N boundaries:

| Partition | Dates inclusive | Rows |
|---|---|---:|
| Training | 2024-10-24–2026-01-06 | 300 |
| Validation | 2026-01-07–2026-06-01 | 100 |
| Test | 2026-06-02–2026-10-23 | 101 |

Partition manifests record data/manifest/parent hashes and prior exposure. Original datasets and partitions unchanged. The two-year full sample is not two years of initial fitting data: its first 60% supplies about 1.2 years. Initial fits require 26 matured weekly examples, reducing the training-period scored sample further. This shorter sample/estimation variance is a material cost of the user's split.

## Fixed model and staged protocol

Code: `src/contributors/jimmy/jimmy_sp500_recent_weighted_ridge.py`; current script hash in immutable protocol. Local branch `research/jimmy-sp500-exploratory-validation`, baseline commit `278255703355b8aeaf68ef548c14540c6cf06094`; contributor addition uncommitted, shared agent code unchanged. Reuses Agent 2 examples, causal factors, metrics and bootstrap. Actual calls and outcomes below.

Five-session fractional momentum P[t]/P[t-5]-1, Friday noon UTC origin, next-Friday official S&P price-index close. Recency rationale: local return relationships may adapt more quickly to changing conditions; alternatives include noise amplification, short effective samples and unstable regime extrapolation. Forecast expected simple return via weighted Ridge alpha=1 with weighted standardisation and unpenalised weighted-mean intercept.

Weights: w_i = 2^(-age_i/H), age in calendar days since the example's assumed label availability at fit time. Primary H=91 days (about 13 weeks); H=182 sensitivity; uniform Ridge and unchanged price as controls. Weights normalised to sum n so fixed alpha has a comparable total-weight convention. Effective n = (sum w)^2/sum(w^2), retained in fit audits. A longer delay reduces an example's eligibility; weights cannot admit future labels. At most two calendar years of earlier forecast origins are eligible, and all labels must have matured. Since the full selected sample spans two years, the maximum-window constraint does not yet discard an older training example within this run.

Protocol was written before numerical training evaluation. No half-life, factor, alpha or gate tuning after results. Training: expanding eligible examples up to the two-year cap, weekly walk-forward, minimum 26 matured examples. Validation: freeze all models at training end and evaluate only origins after that cutoff with targets inside validation. Diagnostic test: refit unchanged settings on the first 80%, then freeze throughout the last 20%. Earlier as-of validation/test prices can supply later factors/base, never update fitted parameters during either frozen evaluation stage. Targets crossing a partition's far boundary are excluded; no borrowing labels from the next partition.

The protocol expressly authorised diagnostic test continuation regardless of validation outcome under Jimmy's end-to-end instruction. A failed validation gate therefore remains a failure, not approval to promote the model. Main acceptance remains lower MAPE, block8 paired upper interval below zero and maximum APE no worse than unchanged. No alternate model automatically selected by best reported error.

## Results

| Stage | Origins | Unchanged MAPE % | Uniform Ridge % | Weighted 182-day % | Primary 91-day % |
|---|---:|---:|---:|---:|---:|
| Training walk-forward | 32 | 1.352422 | 1.227361 | 1.237172 | 1.230663 |
| Frozen validation | 19 | 1.685705 | 1.819905 | 1.909497 | 2.040957 |
| Frozen diagnostic test | 18 | 1.406962 | 1.397686 | 1.458950 | 1.573238 |

Primary training gates all pass under the stated assumptions, but uniform Ridge has marginally lower training MAPE. Validation: all gates fail; primary maximum APE 5.364990% versus unchanged 4.229545%; RMSE 178.362768 versus 144.841289 index points. Test: average-error and interval gates fail, maximum-error gate passes; primary maximum APE 3.652588% versus unchanged 4.125098%, but RMSE 137.331060 versus 124.936132. Therefore primary overall acceptance fails on validation and test. In test, uniform Ridge has slightly lower MAPE than unchanged but worse RMSE (126.451003); this does not justify a post-result switch or claim of robustness.

Primary paired APE-difference 95% circular-block-bootstrap intervals, block 8: training [-0.214676, -0.025372], validation [-0.013813, +0.758908], test [+0.052826, +0.275397] percentage points (primary minus unchanged). Fixed 2,000 resamples, seed 20261101; block 4/13 sensitivities saved. With only 18/19 later origins, blocks of 8/13 leave very few effective blocks; intervals are fragile descriptive diagnostics, not robust significance evidence. They cannot fix prior data exposure or unverified timing.

**Finding:** greater recency weighting has not demonstrated a dependable advantage in this two-year split. It improves some training and test maximum-error measures but worsens later average errors. Do not adopt a shorter half-life, switch specifications or remove failed gates retrospectively. Further half-life searches would add researcher discretion to already exposed data.

## Reproduction, calculations and checks

Run root `data/research/jimmy/2026-11-02-sp500-recent-weighted-r09`. Contains frozen protocol/hash, three byte-preserving partition snapshots/manifests, per-stage access markers, prediction CSVs, result/fit-state audits and integrity inventories, training-end states and final checks.json. Existing Python 3.12 research environment (NumPy 2.5.4, pandas 2.3.3); no installation, live AI or API retrieval needed.

```powershell
python -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge partition
python -m pytest -q tests/agent2/test_jimmy_sp500_recent_weighted.py --basetemp .tmp/sp500-recent-weighted-tests-r09
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge training
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge validation
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge test
```

All actual commands succeeded. Driver refuses overwriting existing run/stage directories; a separately labelled replication must use a distinct ROOT and preserve original records. Three synthetic tests passed (three existing timedelta warnings): uniform weights match shared Agent 2 Ridge; weighted solution matches independent augmented least squares; negative ages rejected and future labels ineligible. Independent output checks recomputed all stage/model MAPEs, checked stage SHA256 inventories and verified validation states exactly equal training-end states. All passed. Numerical/calendar and identity quality checks ran before calculations; no data fill or target shifting. No new full-suite execution claimed for this isolated contributor driver.

## Limitations, next steps and publication

Current Yahoo history does not establish original publication/finalisation or revisions. Availability remains an assumed one hour after XNYS close, with point-in-time verification absent. Full sample overlaps previously exposed test dates. Small weekly sample, weight-driven effective sample reduction, overlapping observations, frozen-versus-refitted differences and repeated research choices limit interpretation. This is neither a fresh final test nor a current coursework forecast. Agent 3 and group approval not created.

Next: peer review the negative result and decide whether to retain the original simple model/unchanged benchmark rather than continue tuning. Why: this bounded recency hypothesis failed later-stage average-error criteria, and additional searches on exposed data cannot deliver independent validation. Any further hypothesis should define a new evaluation strategy or future prospective observations. No claim that every possible improvement has been exhausted.

Jimmy subsequently explicitly requested finalisation and upload of this candidate to GitHub and shared Drive. See the [finalised package and reproduction instructions](recent_weighted_r09/README.md) and [aggregate evidence/frozen states](recent_weighted_r09/aggregate_evidence.json). This publishes a candidate for comparison, not a final selection or group decision. Raw datasets, secrets, logs and personal files remain excluded.

Publication finalisation removed an import of the unpublished contributor bootstrap helper, retaining identical seeded interval calculations, and added configurable output/source directory options. The executed research script hash remains in the frozen original protocol within the evidence JSON; the finalised script hash is recorded separately there. Original executed script was preserved locally. Four targeted tests now pass, and all nine stage/block intervals reproduce from saved predictions. No outcomes were rerun or changed. Changes and their distinction from the executed version are explicit.
