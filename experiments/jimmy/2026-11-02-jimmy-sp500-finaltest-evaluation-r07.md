# Jimmy: authorised one-time S&P final-test evaluation, r07

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Local exploratory historical research. No submitted forecast, production/model/group approval or publication.

## Authority and frozen evidence

Jimmy explicitly requested execution after review of the [r06 frozen candidate and protocol](2026-11-02-jimmy-sp500-finaltest-protocol-r06.md). This authorises opening the original final 20% for this one-time evaluation, not tuning on it, publication or automatic model adoption. PROJECT_STATE.md, original split metadata, r06 protocol/record, development-reader checks and frozen-state/benchmark code were inspected. Builds on Jimmy's modelling with the Agent 1 teammate's original Yahoo acquisition; existing findings/alternatives and attribution preserved.

Protocol SHA256 verified against both pinned expected hash and sidecar before access: `a1394ad9ba15e853784cbaf2afedfea06df50eeadce6299b77a57099fd7e6306`. A once-only exclusive `finaltest_access.json` marker is reserved at the original r06 protocol directory, preventing silent replay by merely changing the output directory. Marker records explicit current execution authority, original protocol hash, time and evaluator hash; original protocol's pre-authorisation status is not rewritten.

Code: `src/contributors/jimmy/jimmy_sp500_finaltest_evaluation.py`, SHA256 `0f37e14370eab5b1e603128e04895e6c53c7ffa87b30c6c062736e97838eef96`. Branch `research/jimmy-sp500-exploratory-validation`, baseline immutable commit `278255703355b8aeaf68ef548c14540c6cf06094`; new contributor code uncommitted. Shared agents unchanged. No new API retrieval or paid access.

## Inputs and execution

Opened the original 846-row Yahoo S&P price-index final-test partition, 2023-06-12–2026-10-23. CSV SHA256 `66c31b31ecd791cdbc9c36e2a6bc915e33c7bd1bf2675265c6c9258525bed40a`; manifest SHA256 `b7be60f875c1d07a1865ca7b7d2b9bf27699301918665077aeba6c7488019290`. Hashes, date bounds, dataset identity, units, unknown publication metadata and numeric/calendar quality verified. Earlier development closes provide pre-origin factor history only.

Exact r06 states restored: five-session momentum Ridge(alpha=1), fitted once from 676 matured development examples, with unchanged-price benchmark. Friday noon UTC origins predict following-Friday official price-index closes. No fit call or parameter/scaler update on final-test values. As-of features/base and target boundaries checked. Each forecast independently recomputed from saved coefficients/scaler and matched to numerical tolerance; model states verified unchanged after evaluation.

169 paired origins from 2023-06-16 through 2026-10-16. Six noneligible target origins explicitly excluded and saved. Numeric/calendar quality did not require review. Historical availability is still assumed one hour after XNYS close; publication and revisions are not thereby verified.

## Results and unchanged acceptance decision

| Metric | Unchanged price | Frozen Ridge |
|---|---:|---:|
| MAPE % | 1.649801 | 1.612468 |
| Maximum APE % | 12.203788 | 12.448365 |
| RMSE, index points | 123.760887 | 122.382720 |

Ridge average error improves by 0.037332 percentage points (2.26285% relative to benchmark error). Primary 95% circular-block-bootstrap paired APE difference interval, Ridge minus benchmark, is [-0.072102, -0.002291] percentage points at block 8. Sensitivities: block 4 [-0.070163, -0.002496]; block 13 [-0.071093, -0.002950]. All favour lower mean APE under the dependence/stability assumptions, although upper bounds are close to zero. This is conditional descriptive inference, not proof of universal superiority or point-in-time validity.

Predeclared gates: lower MAPE **passes**; paired upper interval below zero **passes**; maximum error no worse **fails**. Overall acceptance **fails**. Preserve that decision: the favourable average-error evidence does not authorise deleting the tail-risk rule after seeing results. This is a mixed finding, not a statement that Ridge never helps. It improves mean errors in this period, but fails the chosen joint average/severe-error criterion.

## Reproduction and checks

```powershell
python -m pytest -q tests/agent2/test_jimmy_sp500_finaltest_access.py tests/agent2/test_jimmy_frozen_validation.py --basetemp .tmp/sp500-finaltest-tests-r07
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_finaltest_evaluation --output data/research/jimmy/2026-11-02-sp500-finaltest-evaluation-r07 --authorised-final-test
```

Both commands succeeded. Five targeted synthetic tests passed, four existing timedelta deprecation warnings: explicit-authority/path guards, frozen-state restoration, future-value isolation and deterministic bootstrap. No new full-suite result asserted. Python 3.12 research environment reused. Actual tool record includes output, errors/corrections and numerical checks; no fabricated forecast or approval.

Output directory contains immutable copied protocol, final-test predictions, results with yearly statistics/exclusions/quality, and integrity hashes. Together with source inputs/code, arithmetic is reproducible offline without AI/API access. The execution gate intentionally refuses a second run against the reserved protocol; a separately approved, explicitly labelled replication must preserve this original record and its already-exposed status, rather than silently deleting the marker or overwriting results.

## Limitations and next action

The final test has now been opened and must never be described as untouched again. Continued model adjustment would turn it into development evidence; no repeated tuning/evaluation is authorised here. Source publication/finalisation/revision evidence remains missing; as-of checks depend on assumptions and cannot certify leakage-free performance. Dependent errors, short sample, previously researched model choices and regime sensitivity limit inference. Frozen evaluation differs from prior weekly-refitted development policies, as declared before opening.

Next: human review of the mixed result and failed overall gate. Decide whether to retain Ridge only as an explanatory research method, use unchanged price as a forecast fallback, or pursue a separately justified study with a new evaluation design. Do not claim final-test failure was a pre-approved permission to switch models. Group approval remains necessary for the eventual submitted method and forecast. Actual coursework cutoff/target are 2026-11-13 noon UTC and 2026-11-20 official S&P close; this historical test is not that forecast or Agent 3 approval.

Prepared for possible shared GitHub review: attributed result, evaluator and synthetic tests with permitted reproducibility metadata. Downloaded data, machine-specific logs and private source documents excluded by default. All work remains local/unpublished: no push, PR, shared-index or Drive change. Publication requires explicit consent.
