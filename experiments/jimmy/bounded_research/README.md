# Jimmy's bounded training research runner

This local implementation borrows the fixed evaluator, bounded experiment and result-ledger pattern from [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) and its [experiment instructions](https://github.com/karpathy/autoresearch/blob/master/program.md), inspected 3 November 2026. It reuses Jimmy's existing Agent 2 calculation engine, not Karpathy's language-model code. No new dependency or GPU is needed. Original Agent 1 acquisition remains the Agent 1 teammate's work.

## Contract and execution

Use an ordinary Agent 2 experiment configuration with an explicitly authorised **training-only** snapshot and its CSV/manifest hashes. Do not pass a whole dataset and ask the runner to slice it: broad manifests are refused before CSV access. The first 60% must already be isolated by the acquisition/partition process. A self-declared training label cannot prove that a contributor has supplied the correct partition; review the provenance and previously recorded split boundaries independently.

The search JSON declares 2–8 disjoint chronological evaluation folds **within that training partition**, 1–8 candidates and a maximum experiment count. Each inner fold uses Agent 2's causal, label-maturity-aware walk-forward fitting; later folds may use matured observations from earlier folds. This is training-only model development, not a fresh outer validation estimate. Keep the separate next 20% and final 20% closed.

Candidates may vary only existing OLS/Ridge models, Ridge alpha and expanding/rolling training windows. Factors, horizon, sources, origins, timing assumptions and scoring implementation are fixed by the protocol. The accompanying example uses synthetic-era dates; it is a schema example, not an approved S&P experiment or a statement of your current training dates.

```powershell
python -m src.contributors.jimmy.jimmy_sp500_bounded_research freeze --config TRAINING_CONFIG.json --search experiments/jimmy/bounded_research/search.example.json --output NEW_PROTOCOL.json
python -m src.contributors.jimmy.jimmy_sp500_bounded_research run --protocol NEW_PROTOCOL.json --sha256 HASH_RETURNED_BY_FREEZE --output NEW_RUN_DIRECTORY
python -m src.contributors.jimmy.jimmy_sp500_bounded_research verify NEW_RUN_DIRECTORY
```

The freeze step validates data contracts without evaluating candidates, reserves a new protocol file, and pins evaluator/runner code and dependency versions. The run refuses a changed protocol, evaluator or environment. Source hashes are rechecked by Agent 2 for every fold. Exact-version method-card acceptance remains governed by the existing Methods Library. Reproduction uses the same protocol/hash with a **new** output directory and the same frozen input paths/environment; inputs are referenced by checksum, not copied into this wrapper's bundle. Retain the original authorised snapshots. These local bundles may contain private paths: do not publish them unredacted.

## Results, failures and stopping

Each candidate has a reserved folder and start record. Fold predictions, source checks, fitted-state audits, exclusions, failures and metrics are saved. Append-only-by-convention `ledger.jsonl` retains all attempts. The runner stops after the declared list; there is no adaptive proposal loop. Any incomplete evaluation fold fails the candidate. Different candidate comparison samples are refused. An incomplete search has no overall ranking.

Complete searches report pooled training-fold MAPE ranking and a separate no-worse-worst-APE gate versus unchanged price. A top ranking does not imply a gate pass, uncertainty significance or adoption. MAPE is this runner's explicit research objective; it is not a claim that MAPE equals MASE or that the coursework's official scoring rule has been verified here. Repeated searches can overfit training folds; a new protocol must disclose previous attempts rather than resetting the research history. Budget limits apply per protocol, not globally across all future protocols.

Bundle checksums detect accidental changes but are neither signatures nor OS write protection. Agent/evaluator source hashes prevent unintended drift in this runner; an administrator can deliberately replace code and hashes. Strict historical availability remains an evidence requirement; exploratory assumptions do not resolve revisions or publication-time uncertainty.

Next: review the implementation and predeclare a small, justified market-data search on an existing first-60% training-only snapshot. Freeze its candidate before any separately authorised outer validation. Do not change the scheduled prospective models or Agent 3 configuration on the strength of training search results.
