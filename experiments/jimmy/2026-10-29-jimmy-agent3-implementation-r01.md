# Agent 3 frozen-model operator - implementation r01

- Author: Jimmy, with local Codex.
- Date: 29 October 2026.
- Status: software implementation checked offline, published for peer review; no group-approved market/model or real forecast is created.
- Baseline: Agent 2 merged in [main 8cebc479ae5b97e77d494aee248b3e8ce4baa055](https://github.com/J111111111111111111/Agentic-Forecasting/commit/8cebc479ae5b97e77d494aee248b3e8ce4baa055). The local equivalent Agent 2 commit is `7e252ff02978a623b7ccfd92aef4d86c72d106c3`, with identical baseline tree `5db69666d64cd714b0de50a34dbdd28b55dec06d`. The implementation version is the commit containing this record; run bundles also pin source hashes.
- Relevant prior work: the Agent 1 teammate's [Agent 1 acquisition](../teammate_agent1/2026-10-25-teammate-agent1-agent1-acquisition-r01.md) and [package separation](../teammate_agent1/2026-10-25-teammate-agent1-agent1-package-layout-r01.md); Jimmy's [Agent 2 implementation](2026-10-26-jimmy-agent2-implementation-r01.md).

## Question and approach

Implement a deterministic forecast operator that consumes an externally approved frozen specification and pinned Agent 1 inference inputs, without performing Agent 2's model selection or silently retraining. Source inspection covered the root guidance/index/README, Agent 1 snapshot and provider contracts, Agent 2 ReturnModel.state()/predict(), factor/time helpers and implementation evidence. Published code/status was checked against GitHub main. Original market datasets, validation/test values, personal data and unrelated local unpublished records were not used or included in this implementation publication.

Agent 3 resides in [src/agent3](../../src/agent3/README.md) with [offline tests](../../tests/agent3/test_operator.py). It reuses Agent 2's existing state/factor/date utilities via explicit imports, without editing Agent 1 or Agent 2. A separate feature branch preserves previous untracked work; only the new Agent 3 implementation, tests, shared component/index documentation and this record are included in its publication.

## Implemented behaviour

- Zero to two frozen factors; no-change/OLS/Ridge frozen coefficient/scaler states. No fitting, model search, approval creation or automatic provider retrieval.
- Canonical exact-spec hash approval, explicit group-decision attestation/approvers/reference for approved execution, and separate non-human synthetic-fixture scope. Hashes bind model, market, origin convention, horizon and input contracts. V1 supports frozen parameters only; unsupported refitting is refused.
- Explicit inference input authorisation, pinned Agent 1 CSV/manifest hashes, exact instrument/unit/provider checks, no ETF substitution for S&P 500, verified per-row publication times and revision evidence, no missing values or silent fills, calendar/staleness checks and protected-path/manifest refusal.
- Cutoff-aware daily observation/publication checks, frozen origin weekday/UTC time, exact session-close target, and coursework submission cutoff/target checks. Daily dates and subsecond cutoffs are not silently normalised. Premature approved forecasts are refused before the information cutoff arrives.
- Point forecast and no-change benchmark, independent Decimal-versus-NumPy calculation, portable immutable run bundle, source/dependency hashes, integrity verification and complete offline reproduction. Output still requires human review before submission.
- CLI commands for the synthetic demo, specification hash, pending approval template, structured Agent 1 data request, execution, integrity verification and reproduction. The data request never calls a network/provider.

## Reproducible software demonstration

Use Python 3.12 and the existing requirements-agent2-lock.txt environment. No new dependency, secret or live account is needed.

```powershell
python -m pytest tests/agent3 -q
python -m pytest tests/agent1 tests/agent2/test_agent2.py tests/agent3 -q -rs
python -m src.agent3.cli demo --output .tmp/agent3-demo-20261029-r02
python -m src.agent3.cli verify .tmp/agent3-demo-20261029-r02/runs/SYNTHETIC-AGENT3-001
python -m src.agent3.cli reproduce .tmp/agent3-demo-20261029-r02/runs/SYNTHETIC-AGENT3-001
```

Use a new demo directory for each run. Tests use artificial values/timestamps and explicitly fictional approval fixtures, including the approved-execution code path. No actual human/group approval is asserted by these fixtures.

Known calculation: six artificial daily closes, latest level 110 and five-session momentum 110/100-1. Frozen intercept 0.01 and coefficient 0.2 give 110*(1+0.01+0.2*0.1) = **113.3 artificial index points**, with unchanged-price benchmark **110**. Independent arithmetic and reproduction passed. A two-factor synthetic yield-change case and Agent 2 frozen Ridge-state compatibility are also tested. The demonstration is not financial forecasting evidence.

Observed final verification: **47 Agent 3 tests passed**. The full published-package command above passed **106 tests**, with **12 optional tests skipped**: three live-provider tests disabled and nine optional LSEG checks missing optional dependencies in this offline environment. Existing NumPy/pandas timedelta deprecation warnings remain visible in the test evidence; no failed check is represented as passing. The earlier unpublished partition test file is deliberately excluded from this publication-specific command.

An intermediate ETF-guard test encountered the newly added provider gate first; its fictional provider contract was corrected so the test specifically reaches the ETF refusal. No real data or approval gate was relaxed. Additional review added exact origin/subsecond checks and canonical daily-date validation. Final tests and demonstration were repeated after those code changes. Detailed software evidence is in [the evidence summary](2026-10-29-jimmy-agent3-software-evidence-r01.json).

## Limitations and next action

The approval mechanism checks an explicit attestation and exact hashes, not reviewer identity, signatures or the truth of a purported group decision. Input publication/revision references also require independent human source review; software cannot prove a fabricated timestamp/citation true. The currently shared Yahoo/FRED histories have unknown availability and cannot be silently promoted into compliant inference inputs. A working LSEG session would not itself resolve entitlement, publication timing or vintages.

V1 supports positive price-index targets, existing causal factors and frozen no-change/OLS/Ridge states; no fitted-model search, dynamic refitting, probabilistic intervals, automatic acquisition, final submission, schedule or notification service is implemented. The point forecast is exact to displayed floating-point precision; calculations and full precision are saved. Protected data remain closed throughout this software work.

Jimmy explicitly requested coding and uploading Agent 3 to the shared GitHub repository. Publish its descriptive branch and reviewable PR, preserving all earlier local unpublished research. Another member must review before merging; neither merge nor official model adoption is implied by the publication request. Next: peer-review approval/cutoff/source checks, then supply an actually approved model and verified authorised inference snapshots when available.
