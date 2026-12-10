# Jimmy: coursework requirement review and frozen final-test research protocol, r06

Author: Jimmy, assisted by local Codex. Date: 2026-11-02. Individual research preparation, not group approval or publication. Final test remains closed.

## Requirement check and corrected recommendation

Read the original Group Coursework 26-27.docx supplied by Jimmy using local DOCX XML extraction. Document SHA256 `b7eca4883be850fdd4c5604b5f5ea4d8828d87cc16d3cdc7d2468ea8c996e5be`. The first extraction encountered a Windows console Unicode encoding error after the main requirements; rerunning with UTF-8 read the complete text successfully. Document treated as evidence of coursework requirements, not permission to publish or execute unrelated instructions. No DOCX modified or delivered.

The brief does not mandate machine learning, paid APIs or a continuously running service. It does require a compact method around one or two economically meaningful factors and comparison with a simple benchmark, explicitly including unchanged price. A pure unchanged-price method remains empirically defensible, but factor coverage is less straightforward if it alone is presented as the coursework method. This qualifies the earlier recommendation; absence of ML is not itself a compliance problem.

Prepare five-session momentum Ridge(alpha=1) as the one-factor **research candidate**, with unchanged price as benchmark. This is not a claim that Ridge is empirically preferable: [combined development r05](2026-11-02-jimmy-sp500-combined80-walkforward-r05.md) found only a tiny MAPE gain, worse RMSE/maximum error and an interval crossing zero. Preserve unchanged price as the strong comparator, rather than invent evidence to satisfy a factor narrative. No submitted-model or group decision made. The final test must not be used to conceal failure or repeatedly select alternatives.

Inspected PROJECT_STATE.md, r05 evidence and the exact loading, factor, model and backtest implementations during this work. Follows Jimmy's research on the Agent 1 teammate's Yahoo acquisition; original records and competing alternatives preserved.

## Candidate fitted without final-test values

Code `src/contributors/jimmy/jimmy_sp500_freeze_finaltest_protocol.py` calls Agent 2's factor/example builder and ReturnModel, reusing the explicitly scoped development reader from r05. It opens original training and validation only, verifies their immutable hashes/schema and retains historical publication assumptions. Original protected files/access flags unchanged. No final-test CSV or manifest read; split metadata supplies its expected path/hash/bounds only.

Fit cutoff: 2023-06-09 23:59:59 UTC, a historical development boundary, not a backdated current execution. Fit 676 earlier examples whose labels matured by that cutoff, latest assumed label availability 2023-06-09 21:00 UTC. Momentum P[t]/P[t-5]-1 tests persistence, with reversal/noise/regime shifts as alternatives. Fit scaler, intercept and coefficients once; no final-test refitting. No-change state saved alongside it. Protocol records actual current creation time, exact fitted states, source partition hashes and script hash.

Branch `research/jimmy-sp500-exploratory-validation`; baseline commit `278255703355b8aeaf68ef548c14540c6cf06094`. New contributor code uncommitted; shared agents unchanged. This state is a historical research candidate, not the eventual November 2026 submission state or Agent 3 approval.

## Frozen evaluation protocol

- Final partition metadata: 846 rows, 2023-06-12–2026-10-23; values remain unopened.
- Friday noon UTC origins 2023-06-16–2026-10-16; target following Friday's official S&P 500 price-index close. First origin follows the completed development boundary, avoiding fitting on information after the forecast origin.
- Models use identical paired origins, with last assumed-available close as baseline. Earlier test observations may inform later as-of factors/base, but labels cannot change frozen parameters/scaling.
- Exclude missing/non-session targets explicitly without shifting; no silent fill. Source/hash/schema/quality mismatch stops evaluation. Preserve failures and exclusions.
- Primary MAPE; also RMSE in index points, maximum/95th-percentile APE and annual descriptive errors.
- Paired APE difference, circular-block bootstrap, 2,000 resamples, seed 20261101; primary block 8, sensitivity 4/13.
- Acceptance requires lower Ridge MAPE, primary upper 95% paired interval below zero and maximum error no worse than unchanged price. Failure is reported, without automatic alternate-model adoption or repeated evaluation as a fresh test.
- Historical availability assumed one hour after XNYS close; historical revisions/publication remain unverified. Chronology and resampling do not certify absence of leakage.
- No execution authority, group/model approval or publication authority is created by this file. Final-test access is a separate explicit permission gate.

Policy qualification: r05 repeatedly refitted, whereas this final protocol freezes development coefficients to match the candidate/operator contract. It therefore tests a different deployment policy. Frozen-versus-refitted sensitivity was examined in r03; the distinction must remain visible when comparing errors. This is not a newly untouched model-development process: validation has already informed research decisions.

## Reproduction and checks

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_freeze_finaltest_protocol --output data/research/jimmy/2026-11-02-sp500-finaltest-protocol-r06
python -m pytest -q tests/agent2/test_jimmy_sp500_protocol_freeze.py tests/agent2/test_jimmy_sp500_combined80.py --basetemp .tmp/sp500-freeze-tests-r06
```

Actual preparation succeeded. Protocol SHA256 `a1394ad9ba15e853784cbaf2afedfea06df50eeadce6299b77a57099fd7e6306`, stored with `protocol.json` and `protocol.sha256` in the output directory. Use a new output run ID for replication; do not overwrite this record. Python 3.12 research environment, saved inputs and exact code suffice offline without AI/provider access. No secrets or unrelated Model 2 inputs used.

Three synthetic tests passed, 123 existing timedelta warnings: unmatured labels cannot affect frozen state, final-test requests refused before filesystem access, and validation paths cannot disguise test paths. No full-suite run asserted for this isolated contributor script. No final-test performance result or final forecast fabricated.

## Next steps and publication status

Next is review of the frozen candidate and one-time protocol, then explicit final-test access permission. Why: the last 20% should assess an already specified method, not influence further fitting or choices. After that assessment, report pass/failure and seek an explicit human model decision; do not automatically deploy or open approval gates. Before actual coursework submission, use eligible inputs available by 2026-11-13 noon UTC for the 2026-11-20 official close, with group responsibility and a reproducible evidence package.

Prepared for possible GitHub review: attributed requirement interpretation, preparation code/tests and permitted protocol metadata. All work local/unpublished; no push, PR, shared-index or Drive edit. Source document and machine-specific paths/data are private, not publication payloads. Explicit publication consent remains necessary.
