# Jimmy: S&P factor, refitting and stability investigation, r03

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Local exploratory follow-up; no group/model approval or publication. Implements the user's authorised steps 2–4 using existing training inputs only. No paid access or new network request.

## Context and evidence inspected

Consulted PROJECT_STATE.md, the existing training driver/configuration and underlying Agent 2 factor, return-model and walk-forward interfaces. This supplements Jimmy's [original training research](2026-10-27-jimmy-sp500-momentum-training-r01.md), [replication](2026-11-01-jimmy-sp500-ridge-research-r01.md) and [failed exploratory validation](2026-11-02-jimmy-sp500-exploratory-validation-r02.md). Original Yahoo acquisition is the Agent 1 teammate's; these factor/policy investigations and interpretations belong to Jimmy. Prior validation failure motivated the questions, so this is not an independent confirmation. Existing work is preserved.

Code: `src/contributors/jimmy/jimmy_sp500_factor_policy_training.py`, SHA256 `fb3c4c1e6a264a86abd12f9c765e5293512122d78449d8aa5fc329247ac76e89`. Local branch `research/jimmy-sp500-exploratory-validation`, baseline immutable commit `278255703355b8aeaf68ef548c14540c6cf06094`; new code uncommitted. Shared agent implementations unchanged.

## Predeclared method

Before loading numerical training data, saved a protocol with three factor alternatives and two policies, fixed Ridge alpha=1, no parameter search, common Friday-noon origins and next-Friday official S&P price-index closes. Variants: five-session momentum (original comparator), twenty-session momentum (longer persistence hypothesis), five-session momentum plus twenty-session volatility (risk-regime hypothesis). Momentum is P[t]/P[t-L]-1; volatility is sample standard deviation of L daily log returns, ddof=1, unannualised. This tests conditional mean returns; adding volatility does not itself create uncertainty intervals or downside protection.

Policies: fit once using only labels matured by 2015-01-02 12:00 UTC and keep coefficients/scaling frozen; or refit weekly on all earlier matured training examples. Both use an unpenalised intercept, training-fitted scaling and the same alpha penalty convention. No unobserved future labels enter either policy. Weekly refitting fits 256 times versus once for frozen. This diagnoses policy sensitivity within training, not whether changing the already examined validation procedure would improve its results.

Input: unchanged authorised training partition, 2010-01-04–2020-01-30; CSV SHA256 `25f51c79717d4886c1d1769f416766441a04e5dae96bef36492a35c0ec113621`, manifest SHA256 `8e8a2b700dbefdddde2dd3bb91300cacea28035cd9fc40a53f7a818727fd66a3`. Agent 2's training-only loader checks access, hashes and schema before modelling. All six cases have exactly the same 256 scored origins, 2015-01-02–2020-01-17. Earlier training dates supply fitting/history. Holiday and unavailable targets are excluded explicitly, not shifted; per-case exclusions saved. Targets are checked against the training-only final event time.

Stability uses calendar years as fixed chronological slices, not market regimes inferred after seeing errors. Severe-error summaries are maximum APE, 95th-percentile APE and mean of the largest ceil(10% of n) APEs. No statistical significance or unique best-model selection is declared.

## Results

Unchanged benchmark: MAPE 1.433841%, maximum APE 9.679631%, worst-decile mean APE 4.564542%.

| Factors | Policy | MAPE % | Maximum APE % | Worst-decile mean APE % |
|---|---|---:|---:|---:|
| Momentum 5 | Frozen | 1.402599 | 10.171641 | 4.585631 |
| Momentum 5 | Weekly refit | 1.410402 | 10.186468 | 4.593434 |
| Momentum 20 | Frozen | 1.416341 | 10.218133 | 4.628815 |
| Momentum 20 | Weekly refit | 1.418905 | 10.075847 | 4.639337 |
| Momentum 5 + volatility 20 | Frozen | 1.404074 | 10.258172 | 4.595228 |
| Momentum 5 + volatility 20 | Weekly refit | 1.412564 | 10.255153 | 4.606999 |

None of the proposed factor alternatives improves average error versus the original five-session factor under the corresponding policy. Weekly refitting does not improve average error versus freezing for any factor set. All six slightly improve average error versus unchanged price but worsen maximum and worst-decile errors. Consequently this investigation offers no clear candidate improving both average and severe errors. Do not promote the numerically lowest MAPE automatically.

Every case loses to unchanged price on yearly MAPE in 2015 and 2016, improves in 2017–2019 and in the three-origin January 2020 fragment. Counts by origin year: 48, 52, 51, 51, 51 and 3. The 2020 slice is too small and predates the pandemic disruption; it cannot demonstrate crisis robustness. For example, frozen momentum-5 MAPE is 1.573890% versus benchmark 1.573169% in 2015, and 1.478532% versus 1.466972% in 2016. Gains are not uniform across time. Calendar-year differences do not identify a causal economic mechanism.

## Reproducibility and checks

Python 3.12.14 research environment, pandas 2.3.3, NumPy 2.5.4. From repository root:

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_factor_policy_training --output data/research/jimmy/2026-11-02-sp500-factor-policy-training-r03
python -m pytest -q tests/agent2/test_jimmy_sp500_factor_policy.py --basetemp .tmp/sp500-factor-policy-tests-r03
```

Actual experiment completed successfully. Use a distinct output run ID to reproduce; the driver refuses overwriting. Run directory contains protocol with exact source config and code hash, six prediction CSVs, six fitted-state audits, summary with annual/overall metrics and exclusions, plus SHA256 inventory. Stored inputs permit offline reproduction without AI or provider access. No validation/test values were opened by this investigation; no changes to partition boundaries.

Two new synthetic tests passed, 301 existing timedelta deprecation warnings: frozen predictions ignore later labels and fit only once; refitted models use only matured labels, agree with frozen at the first origin and reject unknown policy. Run assertions checked target boundaries, feature availability, fitted-label timing and exact cross-case origin matching. No full-suite rerun is claimed; changes are an isolated contributor driver and its tests.

## Limitations, interpretation and next action

Historical publication and revisions remain unverified; one-hour post-XNYS-close availability is an assumption, not source evidence. Paid APIs are not necessary to align decision timestamps, but the present free-history inputs do not solve point-in-time provenance. Chronology checks cannot repair retrospectively corrected values. Prior validation is already exposed; these training comparisons cannot undo that exposure or establish fresh out-of-sample skill. Six exploratory comparisons increase researcher discretion. Calendar slices and tail averages have unequal samples and no independent-error guarantee; repeatedly overlapping training fits further limit significance interpretations.

Preserve the negative findings rather than increase complexity merely to chase lower error. Unchanged price remains a serious benchmark; a future independently justified hypothesis or better source evidence would need a new predeclared record and final-test gate. Agent 3 not run; no exact-model or group approval created. Final test stays closed. No forecast is presented for submission.

Prepared for possible GitHub peer review: this attributed note, driver, synthetic tests and permitted reproducibility metadata. Data and machine-specific logs excluded by default. All work remains local and unpublished; no push, PR, shared-index change or Drive edit. Explicit publication consent is required.
