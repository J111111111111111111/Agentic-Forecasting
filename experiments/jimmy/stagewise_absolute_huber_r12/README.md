# Jimmy: staged absolute-regression and Huber comparison

Completed research candidate comparison, **not final model selection or group approval**. Followed the user's order: first60% training, next20% frozen validation, then unchanged-settings first80% refit. Final20% was not opened by this restart. Historical partitions were already exposed in prior work, so stage separation is not proof of new independent validation.

See [experiment record](../2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12.md), [aggregate evidence and states](aggregate_evidence.json), [stagewise code](../../../src/contributors/jimmy/jimmy_sp500_stagewise_absolute_huber_r12.py) and [tests](../../../tests/agent2/test_jimmy_sp500_stagewise_absolute_huber_r12.py). The required imported bootstrap function is preserved in [the original contributor helper module](../../../src/contributors/jimmy/jimmy_sp500_frozen_ridge_validation.py); do not execute that older module's evaluator to reproduce this restart.

## Method and results

One factor, five-session simple momentum. Friday noon UTC to following-Friday official S&P price-index close, baseline last eligible close. Models: unchanged price, Ridge alpha1, percentage-weighted absolute regression with no penalty, fixed-return-threshold Huber delta0.01 with alpha1 and alpha0 control. Huber is a custom fixed-scale objective, not sklearn's estimated-scale Huber. Absolute-regression weights1/(1+y) use matured training returns only. Solver tolerances, preprocessing, fixed settings and sample provenance are in aggregate_evidence.json.

| Model | Training MAPE %, 256 origins | Frozen validation MAPE %, 167 origins |
|---|---:|---:|
| Unchanged price | 1.433841 | 2.328970 |
| Ridge alpha1 | 1.410402 | 2.318536 |
| Weighted absolute regression | 1.417350 | 2.282295 |
| Huber alpha1 | 1.412606 | 2.287536 |

New candidates improved validation average error but failed the prespecified uncertainty and maximum-error criteria versus unchanged price; severe errors increased. They did not beat Ridge's training MAPE. Do not discard failed gates or select a winner automatically. Combined first80% refit used 676 matured labels and is a fitted-state record, not another evaluation score.

## Inputs and reproduction contract

Original split: training2536 rows 2010-01-04–2020-01-30; validation846 rows 2020-01-31–2023-06-09. Input hashes are preserved in evidence/protocol. Exact frozen raw inputs, per-origin financial predictions and private machine-specific config/logs are excluded from publication. This is not a self-contained dataset bundle: a data rerun requires those original permitted snapshots. New live history can differ and is not exact reproduction. Synthetic tests run without financial inputs or AI/API access.

Requires existing repository shared Agent1/Agent2 modules, Python3.12, NumPy, pandas, exchange_calendars and pytest. No SciPy/sklearn dependency. The [portable training configuration template](training_config_template.json) replaces local absolute paths with repository-relative paths; its hash therefore differs from the original config, without changing numerical settings. With original snapshots in their existing paths, place the template at the CONFIG path named in the stagewise code, only if that path is absent or after separately preserving an existing config. Never overwrite another contributor's configuration.

For a fresh local replication, use a reviewed copy with a distinct ROOT constant and unique run ID. prepare computes exact config/code hashes before stages; existing run files refuse overwrite. Preserve original r12 and interrupted r11 evidence. From repository root:

```powershell
python -m pytest -q tests/agent2/test_jimmy_sp500_stagewise_absolute_huber_r12.py
python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 prepare
python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 training
python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 validation
python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 refit
```

Training accesses training-only snapshot. Validation refuses to start before completed training/state hashes exist; it never refits. Combined refit requires saved separate validation results. No final-test command is supplied in this driver. User approval and dataset-access rules remain applicable to any future experiments.

Seven meaningful synthetic/boundary tests passed again before publication: MAPE identity, absolute solver against exhaustive optima, Huber gradient/robustness, invalid returns, label maturity, protected-loader refusal and frozen validation scoring without fit. One existing calendar timedelta warning. No new financial evaluation merely for uploading.

## Sources, limitations and next action

The [source review](../2026-11-02-jimmy-sp500-methods-source-review-r10.md) and [source register](../methods_review_r10/sources.json) distinguish official documentation, inspected sections and the Agent 1 teammate's prior attributed MAPE-drift work. Source descriptions are not proof of predictive skill. Current Yahoo publication/finalisation and historical revision availability remain unverified; one hour after exchange close is assumed. Repeated exposed samples, dependent weekly errors and multiple comparisons limit conclusions. No executable Methods Library card, official forecast or Agent3 approval created.

Next: peer review the differing training/validation rankings and average-versus-severe-error tradeoff, then continue candidate comparison under a predeclared plan. Final-test access requires a later explicit request. This upload does not make a model decision or authorise merging.
