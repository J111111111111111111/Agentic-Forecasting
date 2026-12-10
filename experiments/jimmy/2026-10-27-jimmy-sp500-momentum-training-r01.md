# Five-session momentum - exploratory training-only run r01

Author: Jimmy, assisted by local Codex. Date: 27 October 2026. Status: exploratory, checked locally and unpublished. Not a group-adopted market, factor or model.

## Question and original evidence

Does five-session S&P 500 momentum improve next-Friday closing-level forecasts over unchanged price? This executes the proposed [EXP-001](EXP-001/README.md) using the newly authorised [first-60% training partition](2026-10-27-jimmy-sp500-partition-r01.md). Agent 1's source was acquired by Teammate (Agent 1); original attribution, frozen input hashes, limitations and immutable baseline are in that linked record. No LSEG data or connection was used for this backtest. The separate Model 2 collection and validation/test values were not used.

Sources actually inspected: PROJECT_STATE.md, the Agent 1 acquisition/package records, Agent 2 implementation/configuration, shared-data README, original manifest metadata, V001/V002 method cards, and the new training-only CSV and derived manifests. No source raw response or held-out numeric values were interpreted.

## Fixed method and timing assumptions

Training coverage: 2010-01-04 through 2020-01-30, 2,536 daily index closes. No missing numeric values or missing XNYS sessions were found in this partition. Historical publication and revision evidence is unknown. This run assumes each complete close becomes available one hour after the XNYS close; all 2,536 availability times are assumed, not verified. Current-history revisions remain possible. Thus these results are exploratory, not a certified point-in-time backtest.

At each Friday 12:00 UTC origin use the last available index close, ordinarily Thursday's. Momentum is P_last/P_five_sessions_earlier - 1, a fractional return. Forecast next Friday's official price-index close using a return model, then P_hat = P_base*(1+r_hat). Training includes only earlier origin labels available before fitting. Fixed models: no-change, OLS and Ridge(alpha=1), with training-only fitted scaling and unpenalised intercept. No tuning search occurred. Economic persistence is a hypothesis; its sign is estimated, not imposed. Reversal, noise and instability are alternatives.

Fixed evaluation origins start in 2015, leaving earlier training history. Minimum 52 matured origin labels; expanding-window default and 156-origin (approximately three-year) rolling sensitivity. Six specifications total. No additional factor or model was selected based on the observed errors. Method references: M001-M003 and V001-V003; source-review limitations are in the Methods Library. Models are fit by squared return loss, not direct MAPE optimisation.

## Observed results

Each policy produced 256 common origins, 2015-01-02 through 2020-01-17, with the last target 2020-01-24. Three models yield 768 forecast records per policy. All runs completed without model failures and reproduced from their saved inputs/configurations. Across all candidate origins, 15 Friday holiday targets and one target beyond available training coverage were excluded with explicit reasons.

| Window | Model | MAPE (%) | Relative MAPE improvement (%) | Worst APE (%) |
|---|---|---:|---:|---:|
| Expanding | No-change | 1.433841 | 0 | 9.679631 |
| Expanding | OLS | 1.410428 | 1.632870 | 10.187059 |
| Expanding | Ridge | 1.410402 | 1.634656 | 10.186468 |
| Rolling | No-change | 1.433841 | 0 | 9.679631 |
| Rolling | OLS | 1.424220 | 0.670998 | 10.310280 |
| Rolling | Ridge | 1.424075 | 0.681063 | 10.307724 |

Interpretation: the regressions modestly reduce average percentage error in this training-only walk-forward exercise, but have worse maximum errors. The difference between OLS and Ridge is tiny and improvement weakens under the rolling policy. This does not establish statistical significance, robustness or held-out improvement. No prediction intervals or formal dependent-error tests were run; weekly labels may overlap. Validation/test evidence is intentionally absent.

## Exact code, artifacts and commands

Engine commit: `7e252ff02978a623b7ccfd92aef4d86c72d106c3` (same source tree as published Agent 2 revision `bdf016454007733d027875975e98ccd8aadf4133`). New driver: [Jimmy's training experiment](../../src/contributors/jimmy/jimmy_sp500_momentum_training_experiment.py), local/uncommitted SHA-256 `e8ed9ede7a411e3989d15ec36dc43bc18b95f7cc5af675338ac0e812825d39d4`. Run bundles record Python/dependency versions, exact engine-source hashes, input hashes, fitted coefficients/scalers and method-card hashes.

```powershell
python -m src.contributors.jimmy.jimmy_sp500_momentum_training_experiment --split-root data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01 --config-root data/agent2/configs/jimmy/2026-10-27-sp500-momentum-training-r01 --output-root data/agent2/experiments
python -m src.agent2.cli experiment reproduce data/agent2/experiments/jimmy/EXP-001-training-expanding-r01
python -m src.agent2.cli experiment reproduce data/agent2/experiments/jimmy/EXP-001-training-rolling-r01
```

Existing IDs are immutable. The driver intentionally refuses overwriting configuration/run directories; use new IDs and paths for a distinct reproduction attempt. Saved configurations, training-only result comparison and decisions: `data/agent2/configs/jimmy/2026-10-27-sp500-momentum-training-r01/`. Run bundles: `data/agent2/experiments/jimmy/EXP-001-training-expanding-r01/` and `.../EXP-001-training-rolling-r01/`. Each contains predictions, all metrics, exclusions, data checks, integrity hashes, environment and decision logs. No errors were hidden; no code change was required to complete these runs.

Next action: peer review the modest average improvement, worse tail errors and unresolved availability assumptions before considering a validation evaluation. Do not open the final test set during model development. The new code, partition metadata and research summary remain local; no new GitHub/Drive publication or official-model approval has occurred.
