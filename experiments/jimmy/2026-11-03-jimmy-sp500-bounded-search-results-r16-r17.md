# Bounded S&P training search and diagnostic follow-up — r16/r17

Author: Jimmy, assisted by local Codex. Date: 3 November 2026. Exploratory training research; no final model or group decision. Branch `codex/jimmy-bounded-training-research`, baseline `278255703355b8aeaf68ef548c14540c6cf06094`; contributor additions remain uncommitted. This follows [r16 preflight](2026-11-03-jimmy-sp500-scoring-training-preflight-r16.md) and [r15 implementation](2026-11-03-jimmy-sp500-bounded-research-r15.md). Significant findings are eligible only for the separately authorised shared model log; no GitHub or other publication is authorised here.

## Question, prior work and method

Does stronger Ridge regularisation or a shorter training window improve Jimmy's five-session momentum model without worsening its largest training error? Original Yahoo acquisition remains the Agent 1 teammate's work. Inspected PROJECT_STATE.md, original split/configuration, r16 preflight and frozen protocol, Agent 2 factor implementation and [Jimmy's earlier factor/policy investigation r03](2026-11-02-jimmy-sp500-factor-policy-training-r03.md). R03 had already tested momentum plus volatility; r17 is a fixed replication under the new fold/audit workflow, not a new discovery or independent validation. The autoresearch-inspired wrapper and sources are attributed in r15.

All computations used only the original first-60% snapshot: 2,536 observations from 4 January 2010 to 30 January 2020; 256 common Friday-noon origins, 2 January 2015–17 January 2020. Three chronological inner folds have 100, 102 and 54 origins. Earlier origins provide training. Each weekly refit uses matured labels only, with training-fitted scaling and an unpenalised intercept. Horizon is next-Friday close seven calendar days after Friday noon; ordinary baseline is Thursday close, about six close-to-close sessions. No protected validation/test CSV or saved outcome bundle was opened. No 80% data merge, new provider acquisition, Bitcoin or unrelated Model 2 input was used.

R16 froze three candidates and budget before execution: expanding Ridge alpha=1; expanding alpha=10; rolling 156-matured-origin alpha=1, all minimum 52 labels. R17 then froze one fixed addition, expanding alpha=1 with momentum5 plus volatility20 (sample SD of 20 daily log returns, ddof=1, unannualised). Four total candidate attempts, with prior research exposure retained. No search over volatility windows or diagnostic thresholds was performed. Adding volatility models conditional mean returns, not an interval or automatic tail protection.

## Comparable results

| Candidate | Training MAPE % | Worst APE % | RMSE points | Historical mean accuracy marks /50 | Worst-error gate |
|---|---:|---:|---:|---:|---|
| Unchanged price | 1.433841 | 9.679631 | 48.611628 | 42.830797 | Reference |
| Ridge alpha=1 | 1.410402 | 10.186468 | 48.268542 | 42.951631 | Fail |
| Ridge alpha=10 | 1.410177 | 10.181266 | 48.266290 | 42.952654 | Fail |
| Ridge rolling156 | 1.424075 | 10.307724 | 48.647051 | 42.885634 | Fail |
| Ridge momentum5 + volatility20 | 1.412564 | 10.255153 | 48.367927 | 42.942164 | Fail |

Every candidate completed; there were no execution failures or origin exclusions in these filtered calendar samples. A failed research gate is distinct from a software failure. The gate, fixed before evaluation, requires candidate worst APE no higher than unchanged price. Every candidate fails. MAPE is the research ranking objective; average coursework-style marks independently use the brief's `max(0,50-5*APE%)`, including its cap. These historical averages are not predicted coursework grades or independent performance estimates.

Alpha=10 ranks first but improves MAPE over alpha=1 by only 0.000224858 percentage points, about 0.016% relative; mean historical accuracy marks improve by about 0.0010 /50. There is no substantive basis here to change live settings. Volatility worsens average and maximum error versus original Ridge; shorter fitting history also worsens both. Original Ridge/benchmark pooled metrics reproduce the earlier training values.

## Diagnostics and competing explanations

Alpha=10 has fold MAPEs 1.529511%, 1.317821%, 1.363640%, against benchmark 1.517947%, 1.377923%, 1.383711%. It loses the first fold and wins the other two: gains are not uniform across time. Its 142 wins out of 256 origins do not establish significance.

Diagnostics were declared in the saved analysis code before computing grouped errors: large realised move means absolute base-to-target return >=2%; reversal means pre-origin momentum times realised return <0; high pre-origin volatility means 20-session daily log-return SD >=1%. These are descriptive cuts, not independently validated thresholds. Realised-move/reversal labels use outcomes retrospectively and must never be predictors or model-selection conditions at forecast time.

For alpha=10, 62 large-move origins have MAPE 3.273278%, versus 0.814753% in 194 smaller-move origins. High-volatility origins (60) have MAPE 2.142613%, versus 1.185962% in 196 low-volatility origins. These associations do not prove a causal mechanism. For realised reversals it outperforms the benchmark by 0.089613 percentage points on average, while continuation cases are worse by 0.037328. This is consistent with estimated reversal/drift effects rather than a reliable persistence story; it cannot be used to select future reversal dates.

The largest alpha=10 error is origin 14 December 2018, target 21 December: actual 2,416.620117, prediction 2,662.662631, APE 10.181266%, versus benchmark 9.679631%. Realised return is -8.825368%. A negative momentum input did not prevent an overly high forecast. A second major miss in February 2018 occurs despite lower pre-origin volatility, so simply identifying high volatility would not cover all large losses. The volatility addition also fails to improve the overall result. Noise, changing coefficients, limited factors and unpredictable news remain competing explanations.

## Reproduction, checks and evidence

Runner: `src/contributors/jimmy/jimmy_sp500_bounded_research.py`; diagnostics: `src/contributors/jimmy/jimmy_sp500_bounded_diagnostics.py`. R15 records the tested environment and 102 passing Agent 1/2 tests, 12 optional skips; that suite was not rerun here because the evaluator/runner was unchanged. Existing code/dependency/method-card pins passed before each execution. All 2,048 predictions (four candidates plus their benchmarks, 256 origins each) independently matched 50-digit Decimal arithmetic from saved fitted states to within 1e-8 index points. Input hashes, identical benchmark origin/target/base/actual values, fitting label maturity, base availability and training target boundaries were checked. Both run bundle checksum inventories verified. No live AI/provider account was needed. The new diagnostic script includes these timing/boundary assertions; no additional unit-test pass is claimed.

R16 bundle: `data/research/jimmy/2026-11-03-jimmy-sp500-bounded-training-r16/`; protocol SHA-256 `94ff8639dd5698a382dd8188b697328be0bd0ae28b632ad3575a3975a15f1da1`. R17 bundle: `data/research/jimmy/2026-11-03-jimmy-sp500-volatility-extension-r17/`; protocol SHA-256 `d2daa851a1c7f28de88e9db3ce08fdff41c2925cb4a2cb6216bf4a0c77bfded3`. Each contains frozen config/plan/protocol, search-run with per-fold predictions, fit/source audits, result ledger, summary and checksums; `diagnostics.json` sits beside the run. R16 also contains `combined_review.json`. Training CSV SHA-256 `25f51c79717d4886c1d1769f416766441a04e5dae96bef36492a35c0ec113621`; manifest SHA-256 `8e8a2b700dbefdddde2dd3bb91300cacea28035cd9fc40a53f7a818727fd66a3`.

Execute `python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_bounded_research run --protocol BUNDLE/protocol.json --sha256 PROTOCOL_HASH --output NEW_DIRECTORY`; then `python -m src.contributors.jimmy.jimmy_sp500_bounded_research verify NEW_DIRECTORY`. Retain the original training snapshots at their frozen paths and exact environment. Run `python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_bounded_diagnostics NEW_DIRECTORY --output NEW_DIAGNOSTICS.json`. Existing destinations are refused, preserving evidence. Local configs contain private paths and raw datasets; do not publish them unredacted.

## Limits and next decision

These are repeatedly exposed training-development periods, not independent out-of-sample confirmation. Multiple prior specifications and repeated searches remain disclosed. Dependent weekly errors, small differences, unstable regimes and no selection-adjusted uncertainty prohibit a reliable-best-model claim. Historical availability is assumed one hour after exchange close and revisions are unverified. Training ends before the pandemic, so crisis robustness is not established.

No candidate cleared the preset gate; no candidate is promoted for validation or final submission. All tested specifications and their fitted-state histories are preserved, but there is no new final inference model. Scheduled prospective candidates and Agent 3 remain unchanged. Next: collect genuinely prospective results through the existing schedule and document economic mechanisms and adverse scenarios for the report; a different model experiment needs a new substantive hypothesis and predeclared protocol, not further tuning of these exposed results. The negative result and limitation are worth preserving in a future scoped PR if Jimmy authorises GitHub publication.

The specifically authorised shared model log was updated in its Model comparisons and Update history & sources tabs with the scoped research summary/table, ID `JIMMY-20261103-R16-R17-TRAINING-FINDINGS`. Revision-guarded writes and connector readback verified the exact table and event ID; a local receipt is saved in the r16 bundle. No forecast register values or archive text were changed. No raw datasets, private absolute paths or code were uploaded, and no GitHub publication occurred.
