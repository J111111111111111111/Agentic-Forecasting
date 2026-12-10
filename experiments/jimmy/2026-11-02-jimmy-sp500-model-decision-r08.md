# S&P 500 model decision for group review

Author: Jimmy, assisted by local Codex. Date: 2 November 2026.

Status: **research findings published for review; model and market selection pending group approval**. Publication is not approval of a forecast, model or coursework submission.

## Findings

Jimmy tested five-session momentum Ridge against unchanged price. Original Yahoo S&P 500 price-index acquisition is attributed to Teammate (Agent 1). Target: following-Friday official S&P 500 price-index close from Friday noon UTC origins; units are index points. Momentum is P[t]/P[t-5]-1, hypothesising short-run persistence, with reversal and instability as alternatives. Ridge alpha=1, standardisation fitted on permitted past examples, unpenalised intercept. No-change predicts the last eligible observed close.

The final evaluation used coefficients/scaling frozen from 676 matured examples in the first 80% development sample. The last 20% was opened only after that protocol was frozen and Jimmy explicitly authorised execution. No test-time refitting or tuning occurred.

| Final-test metric, 169 paired origins | Unchanged price | Frozen Ridge |
|---|---:|---:|
| MAPE % | 1.649801 | 1.612468 |
| Maximum APE % | 12.203788 | 12.448365 |
| RMSE, index points | 123.760887 | 122.382720 |

Origins: 16 June 2023–16 October 2026. Final-test source partition: 846 daily observations, 12 June 2023–23 October 2026; six candidate origins excluded for unavailable/non-session targets. Average absolute percentage error improved by 0.037332 percentage points, or 2.26285% relative to benchmark error. The paired 95% circular-block-bootstrap interval for Ridge minus benchmark APE was [-0.072102, -0.002291] percentage points (block 8, 2,000 resamples, seed 20261101). Block 4/13 sensitivities also had upper bounds slightly below zero. These intervals rely on dependence/stability assumptions.

**Overall acceptance failed.** Lower average error and the paired-interval rule passed, but the predeclared maximum-error rule failed. The favourable average result must not be used to remove that rule retrospectively.

Earlier exploratory frozen validation also failed the joint acceptance rule: 167 origins, Ridge MAPE 2.318536% versus unchanged 2.328970%, with worse maximum error and a paired interval crossing zero. Combining the first 80% for weekly-refitted development gave Ridge 1.771767% versus unchanged 1.790335%, but worse RMSE/maximum error. These are different samples and deployment policies; their absolute error levels are not directly comparable.

Longer momentum, added volatility, weekly refitting and a fixed 50% forecast adjustment did not establish a clear improvement across average and severe training errors. Negative findings are preserved, not discarded. No claim is made about competing contributors' independently developed models.

## Proposed decision, awaiting human agreement

Retain Ridge as the transparent factor-based research method and report unchanged price as the strong alternative. The group must explicitly choose which supplies any submitted forecast after weighing the modest average-error benefit against worse maximum error and source limitations. There is no automatic model switch or Ridge approval after the failed overall gate.

The coursework brief does not require machine learning or paid APIs. It does require a compact method around one or two economically meaningful factors and a benchmark comparison. Unchanged price alone is therefore less straightforward as a complete factor-based coursework method; this is an interpretation for group review, not a ruling from the module team. The uploaded record is research evidence, not a submitted forecast or Agent 3 approval.

## Limitations

- Yahoo current history does not establish historical publication/finalisation or revision vintages. Availability was assumed one hour after XNYS close. This is exploratory evidence, not certified leakage-free performance.
- Training and validation were explored repeatedly. The final test is now exposed; further tuning must not present it as a fresh independent test.
- Weekly observations and fitted training windows can be dependent. Bootstrap assumptions and short regime coverage limit generalisation.
- Frozen final-test evaluation differs from weekly-refitted development. Both were labelled explicitly before final access.
- Source snapshots, per-origin predictions and machine-specific logs remain local. This publication provides aggregate evidence and immutable provenance hashes, not a self-contained dataset or complete reproducible experiment bundle. No credentials, private account details or chat history are included.

## Evidence and verification

See [the aggregate evidence and provenance](2026-11-02-jimmy-sp500-model-decision-r08-evidence.json). Exact final-test protocol SHA256: `a1394ad9ba15e853784cbaf2afedfea06df50eeadce6299b77a57099fd7e6306`. Final evaluator SHA256: `0f37e14370eab5b1e603128e04895e6c53c7ffa87b30c6c062736e97838eef96`. Shared implementation baseline: [278255703355b8aeaf68ef548c14540c6cf06094](https://github.com/J111111111111111111/Agentic-Forecasting/commit/278255703355b8aeaf68ef548c14540c6cf06094); contributor research scripts were uncommitted at execution, with exact hashes retained locally.

Five targeted synthetic checks passed before the final test, covering explicit access guards, frozen-state restoration, future-value isolation and deterministic resampling. Live checks verified input hashes, chronology, independent coefficient arithmetic and unchanged model states. These are software checks, not proof of historical availability. No new test execution or model rerun was performed merely to publish this summary.

## Next steps and why

1. Peer review the results, fixed acceptance rule and source assumptions before choosing a submitted method.
2. Record the group's chosen market/model and rationale explicitly; this separates individual research from group responsibility.
3. Prepare the eventual forecast using inputs available by 13 November 2026 at 12:00 UTC for the 20 November official S&P close, if this market is chosen. This historical study is not that forecast.
4. Keep final-test exposure visible. Any further model development needs a new evaluation design rather than repeated tuning on this period.

Published with Jimmy's explicit request to GitHub for review and the team's Drive Research Notes. No merge, final forecast, group approval or change to another contributor's work is authorised by this upload.
