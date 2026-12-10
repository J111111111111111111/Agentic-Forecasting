# S&P 500 Forecasting Experiments Index (`experiments/jimmy/`)

This directory contains Jimmy Tran's chronological research records (`r01`–`r28`) for the UCL IFTE0007 S&P 500 1-week forecasting project. Every run is immutable, hash-linked to its code and inputs, and preserves negative results alongside improvements.

> **Start here if you only read 4 files:**
> 1. [Agent 2 Research Engine Implementation (`r01`)](2026-10-26-jimmy-agent2-implementation-r01.md) — Core backtesting architecture & anti-leakage design.
> 2. [Agent 3 Frozen-Model Execution Operator (`r01`)](2026-10-29-jimmy-agent3-implementation-r01.md) — Hash-gated inference & independent arithmetic checks.
> 3. [Controlled Minute vs. Daily Model Comparison (`r19`)](2026-11-03-jimmy-sp500-minute-model-study-r19.md) — Main 18-variant benchmark across Training / Validation / Final Test splits.
> 4. [Submission Evidence Package Assembly (`r26`)](2026-11-13-jimmy-r19-evidence-package-r26.md) — Offline-reproducible final verification bundle.

---

## 1. Core Agent Implementations & Data Governance
- [Agent 2 Implementation (`r01`, Oct 26)](2026-10-26-jimmy-agent2-implementation-r01.md) — Walk-forward backtesting engine, causal factors, and Methods Library.
- [LSEG Connection Diagnostic (`r01`, Oct 27)](2026-10-27-jimmy-lseg-connection-r01.md) — Workspace API verification and `.SPX` entitlement audit.
- [Chronological 60/20/20 Partition (`r01`, Oct 27)](2026-10-27-jimmy-sp500-partition-r01.md) — Strict time-ordered train/validation/test split design.
- [Agent 3 Frozen-Model Operator (`r01`, Oct 29)](2026-10-29-jimmy-agent3-implementation-r01.md) — Approved frozen-state execution & independent arithmetic verification.
- [Agents in Tandem (`r01`, Nov 1)](2026-11-01-jimmy-agents-tandem-r01.md) — End-to-end handoff check across Agent 1 → Agent 2 → Agent 3.
- [Publication Timing & Source Audits (`r01`–`r02`, Nov 1)](2026-11-01-jimmy-sp500-timing-methodology-r01.md) — Cutoff methodology, [source audit](2026-11-01-jimmy-sp500-source-audit-r01.md), [source requirements](2026-11-01-jimmy-sp500-source-requirements-r02.md), and [publication search](2026-11-01-jimmy-sp500-publication-source-search-r01.md).

## 2. Model Research, Factor Policies & Loss Ablations
- [Momentum Training Baseline (`r01`, Oct 27)](2026-10-27-jimmy-sp500-momentum-training-r01.md) & [Ridge Research (`r01`, Nov 1)](2026-11-01-jimmy-sp500-ridge-research-r01.md) — Initial OLS and Ridge comparisons against the random-walk baseline.
- [Exploratory Validation (`r02`, Nov 2)](2026-11-02-jimmy-sp500-exploratory-validation-r02.md) & [Factor Policy Training (`r03`, Nov 2)](2026-11-02-jimmy-sp500-factor-policy-training-r03.md) — Momentum-5/20, Volatility-20, and frozen vs. refit policies.
- [Tail-Error Diagnostics (`r04`, Nov 2)](2026-11-02-jimmy-sp500-tail-diagnostics-r04.md) — Worst-case APE analysis and shrinkage gates.
- [Combined-80 Walk-Forward (`r05`)](2026-11-02-jimmy-sp500-combined80-walkforward-r05.md), [Final-Test Protocol Freeze (`r06`)](2026-11-02-jimmy-sp500-finaltest-protocol-r06.md), [Final-Test Evaluation (`r07`)](2026-11-02-jimmy-sp500-finaltest-evaluation-r07.md), & [Model Decision (`r08`)](2026-11-02-jimmy-sp500-model-decision-r08.md).
- [Recency-Weighted Ridge (`r09`, Nov 2)](2026-11-02-jimmy-sp500-recent-weighted-ridge-r09.md) — 91-day and 182-day exponential weighting ablation.
- [Methods Source Review (`r10`, Nov 2)](2026-11-02-jimmy-sp500-methods-source-review-r10.md) — Structured review of literature methods.
- [Stagewise Absolute & Huber Losses (`r12`, Nov 2)](2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12.md) — MAPE-weighted LAD and Huber regression comparison.
- [Bounded Training-Only Research (`r15`–`r17`, Nov 3)](2026-11-03-jimmy-sp500-bounded-research-r15.md) — Predeclared hyperparameter/factor grid ([preflight `r16`](2026-11-03-jimmy-sp500-scoring-training-preflight-r16.md), [results `r16–r17`](2026-11-03-jimmy-sp500-bounded-search-results-r16-r17.md)).

## 3. Minute-Proxy vs. Daily Source Decomposition (`r18`–`r19`)
- [Minute vs. Daily Source Comparison (`r18`, Nov 3)](2026-11-03-jimmy-sp500-minute-daily-source-comparison-r18.md) — Terminal close alignment and timestamp validation.
- [Controlled Minute vs. Daily Model Study (`r19`, Nov 3)](2026-11-03-jimmy-sp500-minute-model-study-r19.md) — Full 18-variant benchmark separating input-source effects from target-definition effects, audited to 50-digit `Decimal` precision.

## 4. Prospective Schedule, Live Logging & Final Packaging (`r13`–`r28`)
- [Prospective Schedule (`r13`)](2026-11-02-jimmy-sp500-prospective-schedule-r13.md), [Live Forecasts (`r14`)](2026-11-02-jimmy-sp500-live-forecasts-r14.md), & [Yahoo Minute Collector Handover (`r20`)](2026-11-03-jimmy-yahoo-minute-collector-handover-r20.md).
- [Missed-Run Reconstructions (`r21`–`r22`)](2026-11-06-jimmy-sp500-missed-nov5-reconstruction-r21.md), [Live Forecasts (`r23`)](2026-11-09-jimmy-sp500-live-forecasts-r23.md), & [Delayed Live Run (`r24`)](2026-11-11-jimmy-sp500-delayed-live-r24.md).
- [Final Readiness (`r25`)](2026-11-13-jimmy-r19-final-readiness-r25.md), [Evidence Package Assembly (`r26`)](2026-11-13-jimmy-r19-evidence-package-r26.md), & [Preliminary Countdown (`r28`)](2026-11-13-jimmy-r19-preliminary-now-r28.md).
