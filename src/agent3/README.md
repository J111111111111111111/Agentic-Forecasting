# Agent 3 - frozen-model forecast operator

Implementation author: Jimmy, with local Codex. Agent 1 acquires data; Agent 2 researches models; Agent 3 executes an explicitly approved, frozen model. No actual market/model has been approved by this implementation, and no coursework forecast is produced by its software demo.

## Installation and offline demonstration

From a local repository checkout, use Python 3.11+ and `python -m pip install -e ".[test]"`. The existing `requirements-agent2-lock.txt` records the tested NumPy/pandas/calendar environment. Agent 3 adds no package dependency or live AI account requirement.

```powershell
python -m src.agent3.cli demo --output .tmp/agent3-demo-r01
python -m src.agent3.cli verify .tmp/agent3-demo-r01/runs/SYNTHETIC-AGENT3-001
python -m src.agent3.cli reproduce .tmp/agent3-demo-r01/runs/SYNTHETIC-AGENT3-001
python -m pytest tests/agent3 -q
```

Use a new output path for every demo. It constructs six artificial prices, an explicitly labelled synthetic approval fixture, and a frozen one-factor model. The known calculation is 110*(1+0.01+0.2*(110/100-1)) = 113.3 artificial index points; benchmark 110. This is arithmetic/software evidence only, not empirical performance or a human/group decision.

## Frozen specification and Agent 2 handoff

The generated fixture's `model.json` illustrates the schema. A real specification must record:

- Model ID, schema version, author, exact source-experiment reference, `usage=approved_forecast`, `trained_through`, `frozen_at` and `refit_policy=frozen_only`.
- Market/calendar, target definition `official_price_index_close`, price dataset, calendar-day horizon, origin weekday and UTC time.
- Approved dataset contracts: dataset ID, provider, instrument/series identifier, units, calendar, recording time where needed, positive-price requirement and maximum staleness.
- Zero to two uniquely named factors: dataset, implemented kind, lookback, observation lag, units, formula, rationale and staleness. Supported factor kinds come from Agent 2: momentum, log return, yield change, moving-average gap, unannualised volatility.
- Frozen `state`, directly compatible with `src.agent2.models.ReturnModel.state()`: `model` (no_change/ols/ridge), `alpha`, `mean`, `scale`, `coefficients`, `intercept`, optional `rank`.

Agent 3 never calls `fit`, chooses a research run or exports/promotes a model automatically. A researcher must explicitly select and review an exact state and its training-period evidence. V1 rejects refitting rules; a future approved deterministic-refitting feature would require separate implementation and tests.

The approved state includes any training-only scaler means/scales. Factors are calculated as of the origin; units are preserved, including percentage-point Treasury changes. An S&P 500 specification rejects ETF identifiers such as SPY and requires XNYS/index points. Other price-index markets can be configured with supported exchange calendars; their target definitions, identifiers and conventions require explicit human review. ETFs, total-return targets and crypto price units are outside V1's price-index contract.

## Human approval

```powershell
python -m src.agent3.cli spec-hash path/to/model.json
python -m src.agent3.cli approval-template --spec path/to/model.json --output path/to/approval.pending.json
```

The template always has `status=pending`, `group_approval_attested=false` and no approvers. Agent 3 provides no command that grants approval. After an actual group decision, humans supply an external approval record containing the exact canonical JSON specification SHA-256, `status=group_approved`, `scope=frozen_model_execution`, `group_approval_attested=true`, a nonempty list `approved_by`, `approved_at`, and a `decision_reference` to the decision evidence. Approval must occur after freezing and by the forecast cutoff. All source/model/input-contract parameters are bound by the hash; a parameter change requires a new approval.

This is a verifiable attestation workflow, not authentication, digital signatures or proof that an asserted group decision is genuine. The team must review approval evidence and file access. Synthetic fixtures use a separate `software_demo_only` scope and cannot count as production approval.

## Agent 1 inputs and cutoff policy

```powershell
python -m src.agent3.cli data-request --spec path/to/model.json --cutoff 2026-11-13T12:00:00Z --output path/to/requested_inputs.json
```

This creates a structured request only; no network/API is called. Use Agent 1 separately for authorised acquisition, then freeze exact inference-only CSV/manifest snapshots. Do not point to `latest.json` or protected historical evaluation datasets. Agent 1's current shared Yahoo/FRED histories have unknown publication availability, so they are not automatically eligible. LSEG session connectivity also does not prove instrument entitlement, publication timing or revision safety.

The execution request JSON has `run_id`, `mode=approved_forecast`, `purpose` (use `submission` for coursework), `spec`, `approval`, `data_access_authorised=true`, timezone-aware `cutoff` and `target`, plus an `inputs` mapping matching the approved dataset names exactly. Each input provides relative CSV/manifest paths, `csv_sha256`, `manifest_sha256`, and specific `availability_evidence` / `revision_evidence` references.

Each Agent 1 CSV needs `date,value,dataset_id,unit,source,available_at,availability_status`. Every row must have explicit timezone-aware publication timestamps and `availability_status=verified`. Original manifests must match dataset/units/provider/instrument and hash. Checks reject missing/nonfinite values, duplicate/unsorted dates, stale inputs, unknown availability, missing revision evidence, publications preceding their observations and any post-cutoff rows. Protected/test/validation/holdout path components and manifests are refused before CSV access.

Daily recording times use the configured exchange close, including DST/early closes. Thus a Friday noon UTC S&P 500 request cannot use that Friday's closing bar. Whole snapshots containing unfinished or later bars are refused rather than silently filtered. Dataset gaps inside factor lookbacks cause rejection. V1 uses a weekday recording-time contract for rate inputs, not a verified Treasury publication calendar; verified per-row publication times and independent source review remain necessary.

Target must be the exact configured market closing timestamp and frozen calendar-day horizon. Origin weekday/time must match the approved convention. Coursework `purpose=submission` enforces **13 November 2026, 12:00 UTC**, and the **20 November 2026** market close. A real run is refused before its information cutoff arrives. The target outcome is never retrieved.

Publication/revision references remain assertions to be checked by humans; software cannot prove a fabricated timestamp or citation true. Retrieval after a cutoff cannot itself establish what was known then. No assumed availability lags are accepted in Agent 3, unlike explicitly exploratory Agent 2 research.

## Execute, audit and reproduce

```powershell
python -m src.agent3.cli run --request path/to/execution_request.json --output data/agent3/runs
python -m src.agent3.cli verify data/agent3/runs/RUN_ID
python -m src.agent3.cli reproduce data/agent3/runs/RUN_ID
```

Each run ID is reserved immutably, including failed attempts. The bundle contains the frozen model and approval, authorised input copies and manifests, portable execution request, input checks, feature calculations, point forecast, unchanged-price benchmark, independent high-precision Decimal cross-check, environment/dependency versions, source hashes and SHA-256 inventory. Source/method text hashes survive Git line-ending conversion; input hashes remain byte-exact. Reproduction rechecks source, input and approval integrity and recomputes the result without a live AI/API account. These hashes detect accidental changes, not malicious replacement of an entire evidence package.

The result status is `calculated_pending_human_submission_review`; `human_submission_approved` always remains false. Review and submission are human actions. Nothing is automatically published, sent, scheduled or promoted to an official model. Raw provider responses should remain preserved by Agent 1 under their original provenance; the executable bundle needs the exact approved CSV/manifest versions.
