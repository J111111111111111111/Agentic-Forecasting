# Coursework scoring and training snapshot preflight — r16

Author: Jimmy, assisted by local Codex. Date: 3 November 2026. Local preparation only; no model evaluation, publication or group decision. This follows [bounded runner implementation r15](2026-11-03-jimmy-sp500-bounded-research-r15.md).

## Verified assessment rule

Read the supplied `Group Coursework 26-27.docx` directly, including assessment criteria, information boundary, target definition and evidence requirements. Source file SHA-256: `b7eca4883be850fdd4c5604b5f5ea4d8828d87cc16d3cdc7d2468ea8c996e5be`. The attachment is evidence of assignment requirements, not authority to publish or change research permissions. Initial text extraction hit a Windows terminal encoding error at the minus symbol; UTF-8 output resolved it, and the complete scoring section was then inspected.

The brief defines `E = 100 * abs(F-A) / A`, `D = min(50, 0.5 * E / 0.1)` and accuracy marks `50-D`, rounded to two decimals after proportional deduction. Equivalently: `max(0, 50-5*E)`. It does not specify MASE. Accuracy is 50 marks; quality is 50 marks (written report/evidence 35, presentation 15). For illustration, 1% APE gives 45 accuracy marks; 2% gives 40; 10% or more gives zero. MAPE averages historical APE and is a sensible research proxy, but ranking MAPE is not mathematically identical to ranking mean marks when the 10% error cap binds. The bounded runner's frozen objective remains explicitly MAPE; no exact expected-mark optimisation claim is made.

Information cutoff: 13 November 2026 at 12:00 UTC. Submission deadline: same day at 17:00 London time. Target: 20 November at 21:00 UTC; S&P candidate target is the official S&P Dow Jones price-index close. Group approval, eligible inputs, one binding point forecast and an offline reproducibility bundle remain required.

## Verified training input

Inspected PROJECT_STATE.md and the linked Jimmy Agent 2/3 implementation records in the preceding implementation work, the [original split record](2026-10-27-jimmy-sp500-partition-r01.md), current training configuration, split metadata and training access declaration. Only training CSV/manifest values were opened. Reading the split metadata does not open validation/test CSVs or their saved outcome files. Historic notes claiming those periods had never been examined are superseded by later exposure disclosures; this task keeps them closed and does not restore independence.

Input: `data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01/training/data.csv`, with adjacent `manifest.json`. Origin: the Agent 1 teammate's Agent 1 Yahoo `^GSPC` snapshot, internal ID `sp500_price`, unit `index_points`.

- 2,536 ordered training observations, 4 January 2010–30 January 2020; first floor(60% * 4,228) original rows.
- CSV SHA-256 `25f51c79717d4886c1d1769f416766441a04e5dae96bef36492a35c0ec113621`.
- Manifest SHA-256 `8e8a2b700dbefdddde2dd3bb91300cacea28035cd9fc40a53f7a818727fd66a3`.
- Hashes matched both the split metadata and saved training configuration. Row count and dates matched. Existing Agent 2 loader found no missing values or missing XNYS sessions.
- All 2,536 availability times are assumptions: exchange close plus one hour. No verified historical publication/revision evidence. This is exploratory research, not point-in-time certification. No new acquisition or provider call occurred.

## Frozen proposed search

Local bundle: `data/research/jimmy/2026-11-03-jimmy-sp500-bounded-training-r16/` contains `training_config.json`, `search.json`, `protocol.json` and `preflight.json`. Protocol SHA-256: `94ff8639dd5698a382dd8188b697328be0bd0ae28b632ad3575a3975a15f1da1`.

Three candidates: expanding Ridge alpha=1 reference; expanding Ridge alpha=10 regularisation sensitivity; rolling 156-matured-origin Ridge alpha=1 window sensitivity. Each has minimum 52 matured labels and the same unchanged-price benchmark. Factor remains five-session fractional momentum. Origin remains Friday 12:00 UTC and target the close seven calendar days later, normally about six close-to-close sessions from the available Thursday baseline. This mirrors the coursework's noon-to-next-Friday-close convention rather than silently substituting a five-session label.

Three disjoint chronological evaluation folds within the original first 60%: 2015–2016 (100 origins), 2017–2018 (102), and 2019–17 January 2020 (54). Origin eligibility is calendar/boundary based, not chosen by observed returns or forecast errors. Non-session targets and crossing-boundary targets are logged before freezing. Earlier training origins provide warm-up; only matured labels enter any fit. Total 256 evaluation origins. Budget is three candidate experiments; MAPE ranking and no-worse-worst-APE gate are unchanged from r15. Code, environment and method cards are pinned by the runner.

No candidate was evaluated in this step. Preflight and protocol creation completed successfully using the existing Python environment. No validation/test data, combined 80% inputs, existing outcome bundles, unrelated Model 2 collection or Bitcoin data were used. All work remains local. Daily prospective forecasts and Agent 3 are unchanged.

Next: execute this frozen search into a new local run directory, inspect all folds, audits and failures, and compare candidates with the benchmark. Its scores will be training development evidence, not fresh validation or proof of a final model. Any later validation or publication must stay within separately authorised scope.

```powershell
python -m src.contributors.jimmy.jimmy_sp500_bounded_research run --protocol data/research/jimmy/2026-11-03-jimmy-sp500-bounded-training-r16/protocol.json --sha256 94ff8639dd5698a382dd8188b697328be0bd0ae28b632ad3575a3975a15f1da1 --output data/research/jimmy/2026-11-03-jimmy-sp500-bounded-training-r16/search-run
```
