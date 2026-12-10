# Jimmy: S&P 500 exploratory frozen-model validation, r02

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Local negative result; no group decision or official-model approval. No publication.

## Authorisation and prior evidence

Jimmy explicitly requested continuing S&P research while noting the limitations. This authorises exploratory validation with unknown historical publication and revision evidence; it does not make the source point-in-time verified or authorise final-test access. The earlier [timing review and interrupted attempt](2026-11-01-jimmy-sp500-timing-methodology-r01.md) is preserved. That attempt wrote an access marker before interruption, so validation is potentially exposed, not pristine independent evidence. This new run is separately identified and does not overwrite the reserved earlier evaluation.

Inspected PROJECT_STATE.md, Jimmy's [Ridge replication record](2026-11-01-jimmy-sp500-ridge-research-r01.md), timing/source requirements and Massive access notes, then the exact saved evaluator and its synthetic tests, training configuration and input manifests. Original Yahoo acquisition is attributed to Teammate (Agent 1); the modelling, protocol and exploratory interpretation are Jimmy's. Current study does not adopt anyone's result as group consensus. No new data retrieval, source substitution or paid API access occurred.

Branch `research/jimmy-sp500-exploratory-validation`, baseline commit `278255703355b8aeaf68ef548c14540c6cf06094`. Existing uncommitted work preserved. Code is the unchanged `src/contributors/jimmy/jimmy_sp500_frozen_ridge_validation.py`; exact SHA256 and training config/input hashes are frozen in this run's protocol. No shared agent implementation was changed.

## Method fixed before renewed access

Prepared a new protocol from the original training-only partition (2010-01-04–2020-01-30), fitting 508 matured examples as of 2020-01-30 23:59:59 UTC. Five-session fractional momentum predicts simple price return. Ridge alpha=1, fitted standardisation and intercept remain frozen throughout validation; unchanged price is the primary comparator and OLS diagnostic only. No refitting, scaler updates, factor changes or tuning on validation outcomes.

Before opening validation, appended current authorisation and the earlier interrupted access history to the protocol and recomputed its hash. Original acceptance rules stayed unchanged: lower Ridge MAPE; upper 95% paired APE-difference block-bootstrap interval below zero; worst APE no greater than unchanged price. Bootstrap: 2,000 circular-block resamples, seed 20261101, primary block 8 origins, sensitivity blocks 4/13.

Friday 12:00 UTC origins from 2020-01-31 through 2023-06-02 target the following Friday's official S&P 500 price-index close. The base price and factors use only information assumed available by origin; availability is assumed one hour after XNYS close. Later validation observations can enter factors at later origins, but never refit the frozen state. Exact-session targets and partition limits are checked; final test is never opened. The original uninterrupted training runs repeatedly refitted, so their errors are not directly the same deployment policy as this frozen evaluation.

## Results

167 paired validation origins completed. Numeric/calendar quality checks passed. Source historical publication and revisions remain unverified.

| Model | MAPE % | Worst absolute percentage error % |
|---|---:|---:|
| Unchanged price | 2.328970 | 14.183440 |
| Frozen Ridge | 2.318536 | 14.518771 |
| Frozen OLS, diagnostic | 2.318598 | 14.518869 |

Ridge's mean improvement is only 0.010434 percentage points of MAPE, approximately 0.448% relative to benchmark error. Primary 95% interval for mean paired APE difference (Ridge minus benchmark) is [-0.068477, +0.052860] percentage points, crossing zero. Block-4 interval [-0.066967, +0.053247]; block-13 [-0.064891, +0.048443]. Neither sensitivity resolves the uncertainty. Worst errors increase.

Acceptance: average-error gate passes; uncertainty and maximum-error gates fail. **Overall protocol fails.** Do not promote Ridge to an approved model or open final test automatically. This is evidence that this frozen specification has not demonstrated a dependable advantage under the stated protocol, not proof no S&P forecast can work. Noise, regime changes (including the pandemic period), weak momentum information and frozen-versus-refitted deployment are competing explanations, not verified causal findings.

## Reproduction and software checks

Run directory: `data/research/jimmy/2026-11-02-sp500-exploratory-validation-r02`. Contains frozen `protocol.json`, `protocol.sha256`, explicit `validation_access.json`, `validation_predictions.csv`, `results.json` and `integrity.json`. Integrity hashes cover outputs and protocol; protocol identifies source/input hashes, frozen states, assumptions and exact script. Frozen source partition inputs remain local. Python 3.12 research environment reused; no installation or live AI/API needed.

```powershell
python -m src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation prepare --output data/research/jimmy/2026-11-02-sp500-exploratory-validation-r02
# Before evaluation, record renewed authorisation and prior interrupted access in
# protocol.json and recompute protocol.sha256, as documented above.
python -m src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation evaluate --output data/research/jimmy/2026-11-02-sp500-exploratory-validation-r02
python -m pytest -q tests/agent2/test_jimmy_frozen_validation.py --basetemp .tmp/sp500-resume-tests-20261102-r02
```

Both actual prepare/evaluate commands succeeded. Use a distinct output run ID for a separately labelled replication; do not overwrite or silently replay the reserved evaluation. Targeted synthetic tests: **3 passed**, four timedelta deprecation warnings. They cover frozen-state transfer, future-value isolation and deterministic dependence-aware resampling. Live evaluator checked data/manifest hashes, input schema and quality, state restoration, as-of features and exact target boundaries. No new full-suite run is asserted; no implementation code changed.

## Limitations and next action

Current Yahoo history may include retrospective corrections; one-hour assumed availability is unverified. A chronological split and bootstrap interval do not repair that uncertainty. Errors are exploratory, not leakage-free historical evidence or proof of significance. Validation is now explicitly inspected and cannot be reused as a fresh independent selection set after alterations. Any new hypothesis must record this exposure and preserve a separate final-test decision gate. No test result, current forecast, exact-model approval or Agent 3 production run was created.

Review the failed gates before any further modelling. A separately justified alternative or better source evidence is a research option, not an approved roadmap. Prepare this attributed negative result, existing evaluator/tests and reproducibility metadata for possible GitHub peer review; downloaded data and machine-specific logs are excluded by default. Everything remains local and unpublished pending explicit consent; no push, PR, shared-index or Drive update occurred.
