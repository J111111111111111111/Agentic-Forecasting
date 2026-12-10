# Jimmy's two-year recency-weighted S&P Ridge candidate

Status: finalised research candidate for comparison, **not a selected final model**. It failed validation and diagnostic-test joint criteria. No group adoption, forecast submission or Agent 3 approval.

See the [experiment record](../2026-11-02-jimmy-sp500-recent-weighted-ridge-r09.md), [aggregate evidence and frozen states](aggregate_evidence.json), [implementation](../../../src/contributors/jimmy/jimmy_sp500_recent_weighted_ridge.py) and [synthetic tests](../../../tests/agent2/test_jimmy_sp500_recent_weighted.py).

## Contract and parameters

Input: existing Agent 1 Yahoo S&P 500 price-index CSV and manifest from the original 60/20/20 source split, identified by immutable hashes in the evidence. No network calls or credentials. The source split's test CSV must be at `protected/test/data.csv`, and its `split_manifest.json` must supply the expected source/manifest hashes. The source must contain 2024-10-24–2026-10-23. That historical source partition has already been explicitly authorised and exposed; its name does not make the new exercise independent.

Output: a new, never-overwritten research directory containing chronological partition CSVs/manifests, frozen protocol, stage access records, predictions, model-state audits, metrics and hashes. No order execution or live forecast. First 300 observations train (2024-10-24–2026-01-06), next 100 validate (2026-01-07–2026-06-01), final 101 test diagnostically (2026-06-02–2026-10-23).

Factor: five-session fractional momentum. Models: weighted Ridge alpha=1, primary half-life 91 calendar days, sensitivity 182 days, uniform Ridge, unchanged price. Weights decay from label availability, normalised to sum n. Weighted feature centring/scaling and response intercept use permitted past inputs only. Minimum 26 matured weekly examples, at most two years of earlier origins. Friday noon UTC predicts following-Friday official close. Training walk-forward; freeze60 for validation; same settings refit80 and freeze for diagnostic test. No tuning between stages.

## Reproduction

Requires repository dependencies plus NumPy, pandas and pytest; original research environment Python 3.12.14, NumPy 2.5.4, pandas 2.3.3. Run from repository root with saved source inputs available:

```powershell
python -m pytest -q tests/agent2/test_jimmy_sp500_recent_weighted.py
python -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge partition --root data/research/jimmy/recent-weighted-replication --source-split data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01
python -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge training --root data/research/jimmy/recent-weighted-replication
python -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge validation --root data/research/jimmy/recent-weighted-replication
python -m src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge test --root data/research/jimmy/recent-weighted-replication
```

These are replication instructions for the explicitly scoped existing source; they are not permission to access other private datasets. Existing stage directories refuse overwrite. User authorisation and group workflow remain applicable to any new work.

Raw inputs and per-origin predictions are **not published**. The evidence JSON provides aggregate metrics, source/input/output hashes and frozen fit states. Therefore an exact data rerun requires access to the original permitted snapshots; a fresh Yahoo download may differ and does not constitute exact reproduction. Synthetic software tests can run without those datasets or live AI/API accounts.

## Results and limitations

Primary MAPE: training 1.230663% versus unchanged 1.352422% (32 origins); validation 2.040957% versus 1.685705% (19); diagnostic test 1.573238% versus 1.406962% (18). Test maximum error improved but average error and RMSE worsened. Primary joint criteria failed in validation and test. Do not select uniform Ridge retrospectively merely because its test MAPE was slightly lower.

All selected dates overlap previously exposed test dates. Current-history publication/finalisation and revisions are unknown; one-hour-after-close availability is assumed. Small later samples and large bootstrap blocks produce fragile intervals. The first 60% contains about 1.2 years, not two full years of initial fitting. More aggressive recency weighting also reduces effective sample size. These results neither establish independent skill nor support automatic model selection.

The research execution script hash is retained in the original protocol within aggregate evidence. Publication finalisation removed a dependency on an unpublished helper, retained the same seeded bootstrap arithmetic and added configurable output/source paths. Four synthetic tests passed; all nine saved block intervals were independently checked against the finalised helper. No new market-data evaluation was performed merely for publication.

Next: peer review as another candidate in the model collection, compare hypotheses and failure cases without declaring a final choice, and design any further evaluation with prior exposure visible. No final decision has been made.
