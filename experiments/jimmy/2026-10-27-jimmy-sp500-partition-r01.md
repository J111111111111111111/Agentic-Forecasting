# Chronological S&P 500 partition - r01

Author: Jimmy, assisted by local Codex. Date: 27 October 2026. Status: checked locally, unpublished; not a group decision.

The user explicitly authorised applying a chronological 60/20/20 split to the shared S&P 500 snapshot, excluding the separate Desktop Model 2 collection. Validation/test prices remain unevaluated. The source is the Agent 1 teammate's [Agent 1 acquisition](../teammate_agent1/2026-10-25-teammate-agent1-agent1-acquisition-r01.md), available in immutable [baseline 46c0d97](https://github.com/J111111111111111111/Agentic-Forecasting/commit/46c0d97e01221714f351fcf94f1a230fd6a9525b).

## Input and policy

Input: `shared_data/2026-10-25/sp500_price/data.csv`, Yahoo `^GSPC`, index points. Original CSV SHA-256: `e8322aea157372772543ed82d4bfd52b8a67ba334b992fe4dd96effe7a96e667`. Original manifest SHA-256: `b0790b8434fd57c9a0607d7183ff9306426e9b066b203b6ad1c1ff4206b43974`.

Cumulative cutpoints are floor(0.6*N) and floor(0.8*N), on 4,228 ordered, unique date rows. No shuffle, imputation, price-based selection or changes to the original source. Only date fields were interpreted during splitting; other CSV fields were copied as opaque bytes. Protected folders are workflow boundaries, not encryption or OS permissions.

| Partition | Rows | Inclusive dates | Access |
|---|---:|---|---|
| Training | 2,536 | 2010-01-04 to 2020-01-30 | Authorised for research |
| Validation | 846 | 2020-01-31 to 2023-06-09 | Values not inspected or evaluated |
| Test | 846 | 2023-06-12 to 2026-10-23 | Values not inspected or evaluated |

Small departures from exact percentages reflect integer rounding. Future target labels and their availability must stay within the authorised training boundary. Other factors, if later authorised, must use these same date cutpoints rather than separate row percentages.

## Reproduction and checks

```powershell
python -m pytest tests/agent2/test_jimmy_partition.py -q
python src/contributors/jimmy/jimmy_sp500_chronological_partition.py --source shared_data/2026-10-25/sp500_price --output data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01 --author Jimmy --contributor jimmy
```

Use a fresh output directory for reproduction. Code: [splitter](../../src/contributors/jimmy/jimmy_sp500_chronological_partition.py), [synthetic tests](../../tests/agent2/test_jimmy_partition.py). Engine baseline: local commit `7e252ff02978a623b7ccfd92aef4d86c72d106c3`; new splitter remains local/uncommitted, SHA-256 `b7336bfb7f8fb205412c2d5b31e0f21034bcbc62ee5509640a44246080f79bd7`.

Five synthetic tests passed: rounding/order, opaque nonnumeric holdout sentinels, byte reconstruction, immutability, input-hash rejection and date-column layout. The initial first-column assumption was corrected after inspecting only the real CSV header, then retested. Real split checks confirmed input hashes, chronological/disjoint ranges, original-source preservation and exact raw-byte reconstruction. No financial inference follows from these checks.

Local output: `data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01/`; its `split_manifest.json` stores partition hashes and boundaries, and `training_access.json` records training-only authorisation. Original raw response remains at its existing shared path; no full raw response was copied into training. Publication/revision evidence remains unknown. See the [training-only experiment](2026-10-27-jimmy-sp500-momentum-training-r01.md) for subsequent research; protected partitions were not used there.

Next action: review partition policy and historical availability assumptions. Any publication of this new code, partition metadata or findings requires explicit approval. No shared index or Drive file was updated.
