# Agent 2 - Quantitative Research and Backtesting

Prepared by Jimmy. V1 implements a bounded offline calculation engine plus persistent research instructions for local Codex. The natural-language `plan` command is a transparent routing aid, not an independent language model or a claim to autonomously read literature. Codex performs source consultation, proposals and critical review using this engine.

## Install and first run

Python 3.11+ is required. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m src.agent2.cli models
python -m src.agent2.cli methods search "walk"
python -m src.agent2.cli plan "Does five-day momentum improve short-horizon forecasts?"
python -m src.agent2.cli demo --output .tmp/agent2-demo-r01
python -m pytest tests/agent2 -q
```

For a reproducible calculation environment, `requirements-agent2-lock.txt` lists the tested dependency versions. The demo writes seeded synthetic datasets, two immutable run bundles, predictions, audits, metrics and reports. It reproduces both runs. Synthetic results are software checks, never evidence of market forecasting skill.

## Input/output contract

Agent 1 supplies fixed `data.csv` and `manifest.json` paths, not `latest.json`. Configure the CSV and manifest SHA-256, dataset ID, exact units, calendar, access range, positive-price policy and timing evidence. Agent 2 checks independently before any model calculation. It does not modify original snapshots or call a provider. The manifest must describe training-only coverage before the CSV can be opened. Broad shared snapshots and the separate Desktop Model 2 collection are not automatically eligible.

Use a JSON experiment specification (see the blocked [EXP-001 template](../../experiments/jimmy/EXP-001/experiment.template.json)). Paths are relative to its location. Required decisions include author/contributor, hypothesis, rationale, alternatives, factor formulas/units/mechanisms/failures, model list, method IDs, explicit origins, evaluation range and training policy. The output root is local `data/agent2/experiments` by default, with contributor/immutable-ID subfolders.

```powershell
python -m src.agent2.cli experiment inspect path/to/experiment.json
python -m src.agent2.cli experiment run --config path/to/experiment.json
python -m src.agent2.cli experiment validate data/agent2/experiments/jimmy/EXP-001-r01
python -m src.agent2.cli experiment reproduce data/agent2/experiments/jimmy/EXP-001-r01
python -m src.agent2.cli experiment report data/agent2/experiments/jimmy/EXP-001-r01
python -m src.agent2.cli experiment compare PATH1 PATH2
python -m src.agent2.cli experiment index data/agent2/experiments --contributor jimmy --methods ridge
```

Index filters inspect saved configuration metadata, not unrelated datasets. A run bundles copies of authorised inputs, configuration, environment/code identifier, all predictions, all excluded/failed origins, fitted scaler/coefficient histories, paired metrics, source-card hashes and decision/report files. Checksums verify accidental corruption; they are not digital signatures. Reproduction recalculates predictions and checks original input/method versions without a live AI account. Failed runs keep their reserved ID and failure status; use a new ID for corrections.

## Timing and leakage policy

Default S&P 500 experiment: Friday 12:00 UTC origins, seven calendar days to next Friday's official price-index close. XNYS close times come from the exchange calendar, including DST/early closes. Friday holidays are explicitly excluded with reasons, never silently shifted. The latest available close at Friday noon is ordinarily Thursday's. This is a six-session-close-to-close target over a normal week, not a silently assumed five-session return label.

Each factor uses only rows whose recording and availability times precede the origin. Labels enter fitting only after their target publication time. Rolling windows count matured historical forecast origins; expanding windows retain all eligible origins. Retraining frequency is explicit; scaler parameters and regressors are fitted only on the corresponding training slice. V1 uses fixed hyperparameters, not a search over evaluation outcomes. All models use the same successful origins; failures remove that origin from every model and remain in the audit.

Strict mode requires explicit availability times plus publication and historical revision evidence. Metadata supplied by the researcher remains an assertion to review. Current Agent 1 Yahoo/FRED snapshots have unknown publication times and cannot establish historical vintages. Exploratory mode requires a written availability assumption and never certifies point-in-time validity. No imputation occurs. Missing factor rows cause recorded origin exclusions; staleness limits and market-calendar gaps require review.

## Models, factors and limits

- Tested execution scope: no-change, OLS and Ridge return regressions; fixed Ridge alpha; unpenalised intercept; training-only standardisation.
- Factor scope: simple/log return momentum, yield changes in percentage points, moving-average gap, unannualised sample log-return volatility. Each is an as-of transformation, with explicit lookback and observation lag. No factor selection, sign constraint or economic mechanism is silently inferred.
- Metrics: MAPE, MAE, RMSE, median/worst APE, mean signed error, quantiles, paired relative MAPE improvement and calendar-year breakdowns. MAPE is evaluated on positive index levels, not near-zero returns.
- Topic catalogue only: ARIMA/SARIMAX, VAR, GARCH, Bayesian/regime/state-space models, Lasso/Elastic Net, PCA, trees/forests/boosting, SVR and neural/LSTM methods. New implementations need tests and reviewed references before execution support is claimed.
- Not implemented: nested tuning, purged/embargoed evaluation, formal accuracy significance tests, prediction intervals, official model promotion or Agent 3. Overlapping errors, repeated model searches and regime shifts limit inference.

## Research loop and authority

Jimmy's optional [bounded training research runner](../../experiments/jimmy/bounded_research/README.md) wraps this engine with a frozen candidate list, inner chronological training folds, evaluator/environment hashes, a strict experiment budget and failure-preserving ledger. Run `python -m src.contributors.jimmy.jimmy_sp500_bounded_research --help`. It does not modify this evaluator, open outer validation/test partitions, select an official model or change scheduled prospective forecasts.

Search methods, inspect relevant original sources, identify missing data, propose a bounded configuration, run calculations, inspect checks/failures, compare identical targets, challenge alternatives and preserve the record. New knowledge goes through pending review, not automatic trust. Review [methods_library](../../methods_library/README.md) for the hash-specific acceptance workflow.

No official model status is accepted by the engine. Group approval and Agent 3's frozen specification remain separate. Do not use a low MAPE alone as proof of robustness or market selection.
