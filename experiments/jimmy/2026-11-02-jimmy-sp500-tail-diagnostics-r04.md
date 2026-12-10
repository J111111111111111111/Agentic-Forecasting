# Jimmy: S&P training-tail diagnosis and bounded improvement check, r04

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Local exploratory negative result. No group decision or publication.

## Scope, prior work and stopping rule

Jimmy requested examining large training errors, with permission to open validation afterward when improvements are exhausted. No finite investigation can establish that no possible improvement remains. This run uses a bounded review: diagnose as-of training conditions, evaluate one fixed shrinkage candidate, and stop if it fails the declared training gates. Do not search many weights or condition thresholds to manufacture an improvement. Final test remains unauthorised and closed.

Read PROJECT_STATE.md and [r03 factor/policy investigation](2026-11-02-jimmy-sp500-factor-policy-training-r03.md), and inspected underlying factor definitions, training configuration and saved r03 training predictions. This follows Jimmy's modelling on the Agent 1 teammate's Yahoo acquisition; no other contributor's findings are adopted. The [r02 validation result](2026-11-02-jimmy-sp500-exploratory-validation-r02.md) was already exposed before this follow-up, so this is not independent hypothesis development. Earlier evidence and attribution preserved.

Code: `src/contributors/jimmy/jimmy_sp500_tail_diagnostics.py`; baseline commit `278255703355b8aeaf68ef548c14540c6cf06094`, local branch `research/jimmy-sp500-exploratory-validation`. Code SHA256 and source-prediction SHA256 recorded in protocol/summary. No shared implementation changes.

## Methods

Before loading numerical inputs, saved a protocol for a single 50% forecast shrinkage: P_base + 0.5*(P_Ridge-P_base). Rationale: reduce exposure to a noisy estimated conditional mean while retaining some signal. Weight is fixed, not chosen by a grid search. Gates: lower MAPE, maximum APE no greater and worst-decile mean APE no greater than unchanged price. These gates are descriptive research filters, not statistical proof.

Use the original frozen five-session momentum forecasts on the same 256 training-period origins as r03. Obtain twenty-session trailing daily log-return sample volatility and five-session fractional momentum through Agent 2's as-of factor function. Define high volatility using the 75th percentile of rolling volatilities available strictly before 2015-01-02 noon UTC. The threshold is not fitted to later error outcomes. Diagnose the ten largest Ridge errors, recognising outcome-based selection and small sample size. No event/news attribution or external source lookup is claimed.

## Findings

Six of the ten largest Ridge errors occur above the pre-2015 volatility threshold; eight have negative recent momentum. Across all 256 origins, 58 have high volatility and 198 do not. In high volatility, Ridge MAPE is 2.128602% versus unchanged 2.188060%; otherwise 1.189932% versus 1.212908%. Thus volatility associates with larger errors for both models, but these aggregate slices do not demonstrate that switching off Ridge during high volatility improves performance. Such a switch is not adopted or retrospectively tuned.

Largest error origin: 2018-12-14 noon UTC, Ridge APE 10.171641% versus unchanged 9.679631%; recent momentum -1.684375%, high trailing volatility. Other large-error origins include 2018-02-02, 2016-01-01 and 2018-03-16. Dates refer to forecast origins, not named market events or proven causes.

| Forecast | MAPE % | Maximum APE % | Worst-decile mean APE % |
|---|---:|---:|---:|
| Unchanged | 1.433841 | 9.679631 | 4.564542 |
| Original frozen Ridge | 1.402599 | 10.171641 | 4.585631 |
| Fixed 50% Ridge adjustment | 1.411874 | 9.925636 | 4.569499 |

Shrinkage reduces original Ridge's severe errors but gives up some average-error advantage; both severe-error gates still fail versus unchanged price. Therefore the single candidate is ineligible. No qualifying improvement is found in this bounded investigation. This does not prove that no other model can improve.

## Validation decision and next step

Review complete: no new candidate qualifies to advance. Used the user's conditional permission to review the existing r02 validation results and verify its inventory, rather than reopening financial validation CSVs or replaying the same evaluation. r02 already showed MAPE 2.318536% versus unchanged 2.328970%, worse maximum error and a paired interval crossing zero. It failed two acceptance gates. No new validation performance result is asserted, and there is no basis for promoting a model or opening final test. Repeatedly inspecting the same validation period after modifications would not restore independence.

Next step is methodological review of these negative findings and the unchanged-price fallback, rather than further tuning on exposed data. A substantively new hypothesis would need an independently justified protocol and an explicit decision about evaluation independence. Exact-model approval and Agent 3 operation are separate, unfulfilled gates.

## Reproduction and verification

Python 3.12 research environment, pandas 2.3.3 and NumPy 2.5.4. Command actually completed:

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_tail_diagnostics
```

Output: `data/research/jimmy/2026-11-02-sp500-tail-diagnostics-r04/`, including protocol, summary with training-loader hashes, all training diagnostics, top-ten records and checks.json. Driver refuses overwrite; a separately labelled replication must use a new output path. Frozen source training inputs and saved r03 forecasts enable offline reproduction. The research environment supplies packages only; unrelated Model 2 data unused.

Independent arithmetic recomputed all three MAPEs/maxima directly from saved predictions, checked 256 unique origins and exact 50% adjustment, then verified every r02 inventory entry before reading its saved result. All checks passed; existing validation gates confirmed failed. No new automated unit-suite result is asserted for this calculation-only investigation. No validation CSV or final-test CSV opened; no API request, model approval, push, PR, shared-index edit or Drive change.

## Limitations and publication status

Historical publication/revisions remain unverified; one-hour-after-close availability is assumed. Diagnostic top-ten selection, repeated exploratory use of training and prior validation exposure restrict interpretation. Volatility associations are not causal, and shrinking price forecasts does not guarantee reduced out-of-sample tail risk. This study neither certifies leakage-free performance nor supplies a coursework forecast.

Prepared for possible GitHub peer review: this attributed negative result, calculation script and permitted provenance/check summaries. Downloaded datasets and machine-specific logs excluded by default. Work remains local and unpublished pending explicit consent. Preserve the prior alternatives and failed checks rather than silently replacing them.
