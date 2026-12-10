# Bounded training research implementation — r15

Author: Jimmy, assisted by local Codex. Date: 3 November 2026. Local draft; no publication or model adoption. Branch: `codex/jimmy-bounded-training-research`, based on `278255703355b8aeaf68ef548c14540c6cf06094`. Existing contributor files were preserved, including untracked work. No commits, pushes, merges, shared-log edits or live schedule changes were made for this implementation.

## Question and sources inspected

Can the useful experiment-control pattern in Karpathy's autoresearch improve the auditability of Jimmy's existing Agent 2 without exposing outer validation/test data? This is a software hypothesis, not a claim of forecasting improvement.

Inspected root/project instructions and PROJECT_STATE.md, Jimmy's Agent 2/3 implementation notes, Agent 2's README, loader, walk-forward engine, models, metrics, records, library and synthetic tests, plus the Methods Library README. The upstream design sources are [autoresearch README](https://github.com/karpathy/autoresearch) and [program.md](https://github.com/karpathy/autoresearch/blob/master/program.md), inspected during the preceding source review on 3 November. These are moving source links, not a vendored or executed upstream version. No upstream training code was installed or run. Karpathy's design is credited; this wrapper is Jimmy's own adaptation. Agent 1 remains the Agent 1 teammate's acquisition component.

## Implementation and comparison

[Runner](../../src/contributors/jimmy/jimmy_sp500_bounded_research.py), [usage/limits](bounded_research/README.md), [example plan](bounded_research/search.example.json), [synthetic tests](../../tests/agent2/test_jimmy_sp500_bounded_research.py).

Previously Agent 2 accepted fixed model configurations for an individual run; the new contributor wrapper predeclares 1–8 candidate specifications and 2–8 chronological folds within an authorised training-only snapshot. It freezes protocol, evaluator/runner hashes, method-card contents and dependency versions before scoring. Existing Agent 2 label maturity, as-of features, training-only scaling, source checks and unchanged-price comparison are reused unchanged. All declared fold origins must succeed and candidate benchmark samples must match exactly. No alternate source, factor or horizon can be introduced by a candidate.

Outputs reserve a new folder per run/candidate and retain start records, predictions, fitted-state/source audits, successful/failed results, a JSONL ledger, summary and checksums. Complete searches rank pooled inner-fold MAPE and separately report a no-worse-worst-APE gate. A failed candidate suppresses the overall ranking. The declared list is the stopping rule; no adaptive search or automatic promotion occurs. Reproduction requires the same frozen inputs at their original paths, protocol/hash and environment, with a new destination. Checksum verification is provided separately.

## Verification

Interpreter: existing Python 3.12.14 research environment; NumPy 2.5.4, pandas 2.3.3, exchange-calendars 4.13.2. No dependency installation. Synthetic fixture only, source label `synthetic_price`; seeded prices and assigned availability times are software checks, not empirical S&P observations. Actual market data, protected partitions and unrelated Model 2 data were not opened.

Initial targeted command: `python -m pytest tests/agent2/test_jimmy_sp500_bounded_research.py -q --basetemp=.tmp/bounded-tests-r01`: 9 passed. The synthetic completed search used two Ridge alphas and two folds, reproduced identical predictions into a second directory, and verified bundle hashes. Deliberate tampering, boundary errors and an insufficient-training candidate were refused/recorded. Existing NumPy/pandas timedelta deprecation warnings were observed; they are not forecast failures.

Initial regression command: `python -m pytest tests/agent2 tests/agent1 -q --basetemp=.tmp/bounded-regression-r01 -W ignore::DeprecationWarning`: 101 passed, 12 optional tests skipped. A final regression run after adding exact method-card pinning is recorded below. Live provider tests remain disabled. CLI help and `git diff --check` succeeded; Git reported its normal LF-to-CRLF checkout warning.

Final regression: `python -m pytest tests/agent2 tests/agent1 -q --basetemp=.tmp/bounded-regression-r02 -W ignore::DeprecationWarning`: **102 passed, 12 skipped**, 14.38 seconds. This includes ten new bounded-search checks. No live provider call or market evaluation was executed. Final source hashes are saved in the adjacent r15 implementation-evidence JSON; these are the reviewable local version identifiers until publication is authorised.

## Limitations and next action

Training search scores are selection-biased, not untouched validation. The original 60/20/20 split is not changed; this wrapper requires a pre-isolated first-60% snapshot and cannot independently authenticate a researcher’s partition declaration. Previously exposed history remains exposed. Budget applies per protocol; researchers must disclose previous searches. Hashes provide change detection, not signatures or hostile-agent isolation. Original inputs must be retained. This version ranks MAPE; it neither implements MASE nor establishes the coursework's official scoring metric. Publication timing/revisions remain governed by strict evidence or explicitly exploratory assumptions; the wrapper cannot repair missing historical evidence.

Next: review the implementation and predeclare a small market-data search using an existing first-60% training-only snapshot. Freeze any proposed candidate before separate outer validation. No empirical search was performed here, so there is no new model finding or reason to replace live candidate settings. This draft is suitable for a scoped implementation PR after Jimmy authorises publication; PROJECT_STATE.md remains unchanged pending that consent.
