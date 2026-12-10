# S&P 500 Ridge research replication and Agent 3 readiness

Author: Jimmy, assisted by local Codex. Date: 1 November 2026. Status: local exploratory training-only research; no group decision, current forecast or submission.

## Question and prior evidence

Does a fixed Ridge(alpha=1) return model with five-session momentum improve next-Friday S&P 500 closing-level predictions versus unchanged price? This replicates [Jimmy's 27 October experiment](2026-10-27-jimmy-sp500-momentum-training-r01.md), preserving OLS and the 156-origin rolling alternative, and prepares an exact frozen-state Agent 3 handoff. This is not a new independent sample or independent confirmation of the earlier result.

Sources inspected: PROJECT_STATE.md and the relevant Agent 1 acquisition record, Agent 2 training experiment/driver/configuration and backtest/model/factor interfaces, Agent 3 implementation record/operator/CLI contract, and the authorised training partition and manifests. Teammate (Agent 1) acquired the original Yahoo ^GSPC snapshot; source baseline and partition hashes are recorded in [the partition note](2026-10-27-jimmy-sp500-partition-r01.md). No validation/test values, separate Model 2 data or Drive evidence were opened for this experiment. The separate prior LSEG .SPX retrieval was denied; no LSEG observations are used here.

Implementation baseline: local commit `278255703355b8aeaf68ef548c14540c6cf06094`; exact Agent 2 source/environment hashes are recorded in each new bundle. Existing implementations and previous records were unchanged. This run adds ignored local configurations, output bundles and an orchestration probe, without modifying agent packages.

## Method and component outcomes

Agent 1's validation and cutoff functions checked the exact previously acquired training CSV/manifest (no new acquisition). The partition contains 2,536 daily closes from 2010-01-04 to 2020-01-30; no duplicate, missing, nonfinite or unexpected-session observations were found. CSV SHA-256: `25f51c79717d4886c1d1769f416766441a04e5dae96bef36492a35c0ec113621`; manifest SHA-256: `8e8a2b700dbefdddde2dd3bb91300cacea28035cd9fc40a53f7a818727fd66a3`. Agent 1's conservative cutoff check excludes the cutoff-date bar and flags the remaining 2,535 rows as unknown availability; clean numeric/calendar checks do not certify timing. Agent 2 uses the complete training partition under the explicitly exploratory one-hour-after-close assumption.

Agent 2's actual CLI ran and reproduced two fresh immutable runs. Fixed method: Friday 12:00 UTC origins; next-Friday official price-index close; five-session fractional momentum; no-change, OLS and Ridge(alpha=1); minimum 52 matured labels; expanding window and 156-origin rolling sensitivity. Fitted scaling is training-only. No hyperparameter tuning occurred. Each policy has 256 common origins (2015-01-02 to 2020-01-17), 768 predictions and no model failures. Fifteen holiday targets and one target beyond training coverage were excluded explicitly. Results match the original run within numerical precision.

| Policy | Unchanged MAPE % | OLS MAPE % | Ridge MAPE % | Ridge worst APE % |
|---|---:|---:|---:|---:|
| Expanding | 1.433841 | 1.410428 | 1.410402 | 10.186468 |
| Rolling | 1.433841 | 1.424220 | 1.424075 | 10.307724 |

Unchanged-price worst APE is 9.679631%. Ridge's relative average-error improvement is approximately 1.63% expanding and 0.68% rolling; worst errors increase. OLS and Ridge results are very close. No statistical significance, held-out skill or robustness claim follows. Weekly targets may generate dependent errors; no confidence intervals were estimated. The original choices and results were already known before this replication.

## Historical research forecast and handoff

The final expanding Ridge forecast has origin **2020-01-17 12:00 UTC**, target **2020-01-24 21:00 UTC**, prediction **3,322.024590 index points**, unchanged benchmark **3,316.810059**, and observed training-period target **3,295.469971**. Ridge is worse than unchanged price on this individual forecast. The frozen coefficients/scaler came from that origin's saved fit audit, with only matured earlier labels; a separate 40-digit Decimal computation matches the saved forecast. This is a historical backtest example, not today's forecast or a forecast for the coursework target.

Agent 3's actual CLI validated the candidate specification and generated only a **pending** approval template and proposed Agent 1 inference request. The candidate is frozen at the actual current run time, not backdated to 2020. Its state is the last historical Ridge fit, not a refit on the whole training partition or a recommendation for adoption. Direct Agent 3 readiness checks refused both approval and inputs: explicit group approval is absent, and publication/revision evidence is missing. No Agent 3 real-data forecast was executed; its gate was not bypassed. A future submission request still requires eligible inference-only inputs, explicit exact-state approval and arrival of the coursework cutoff. Fresh inputs are not automatically permission to open protected historical evaluation data.

## Reproduce and evidence

Local driver: `.tmp/jimmy_sp500_ridge_research_20261101_r01.py`. Run from the repository with the existing Python 3.12 research environment and repository on PYTHONPATH:

```powershell
python .tmp/jimmy_sp500_ridge_research_20261101_r01.py
```

The driver refuses overwriting its output. For a distinct rerun, copy the driver with a new run ID/output path before execution; preserve the current evidence. No package installation was required. Core commands and return codes are saved in `commands.json`; Agent 2 run/reproduce commands returned zero. No package implementation changed, so the prior same-session 111-pass/12-skip software suite was not repeated; this run instead checked actual bundle reproduction, hashes, calendar/numeric quality, independent arithmetic and refusal gates.

Root: `data/research/jimmy/2026-11-01-sp500-ridge-r01/`. Inspect `agent1_training_quality.json`, `comparison.json`, `historical_research_forecast.json`, `agent3_readiness.json`, `model.pending.json`, `approval.pending.json`, `agent1_inference_request.pending.json`, and `commands.json`. The two `agent2_runs/jimmy/JIMMY-SP500-RIDGE-20261101-{EXPANDING,ROLLING}-R01/` bundles contain frozen inputs/configurations, predictions, metrics, fitted-state audits, exclusions, environment, source hashes and integrity inventories. Use `python -m src.agent2.cli experiment reproduce BUNDLE` to reproduce without rerunning the driver. Existing deprecation warnings remain documented in command evidence.

Limitations and next action: these are current-history Yahoo data with assumed historical publication times and unverified revisions. Strict live operation remains blocked. Peer review the modest average gain, worse tail errors and assumptions before considering validation; keep the final test closed. Significant local evidence and candidate handoff are ready for review, but nothing has been pushed, uploaded or added to the shared register in this request. Publication requires explicit consent naming its scope and destination.
