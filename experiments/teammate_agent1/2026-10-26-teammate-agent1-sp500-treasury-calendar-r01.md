# S&P 500 / Treasury calendar audit and Agent 2 handoff

- Author: Teammate (Agent 1), with local Codex; 2026-10-26; run r01.
- Status: checked descriptive acquisition evidence, not a group decision or forecasting result.
- Question: are Treasury blanks a download failure, and why does S&P 500 have 24 more numeric observations?
- Original evidence: [Agent 1 acquisition record](2026-10-25-teammate-agent1-agent1-acquisition-r01.md), by the same contributor. Input and implementation baseline: immutable commit `f2b7d67a78d51ebaa1d649b7a050775e1c655124` (PR #5). Shared snapshots originate from the authorised acquisition publication, PR #4.
- Inputs: [shared snapshots](../../shared_data/2026-10-25/), specifically each dataset's data.csv, source.raw, manifest.json and quality.json. No new download, replacement or imputation.
- Code: [offline audit](../../src/contributors/teammate_agent1/teammate_agent1_sp500_treasury_calendar_audit.py); its exact version is preserved with this note's Git commit.

## Reproduction and checks

From the repository root in the environment described by requirements-lock.txt (Python 3.12, pandas 2.3.3):

```powershell
python -m src.contributors.teammate_agent1.teammate_agent1_sp500_treasury_calendar_audit
```

The script verifies the CSV and raw SHA-256 hashes against both manifests, checks unique dates, compares every Treasury CSV blank with the original FRED missing marker, and prints the complete asymmetric date sets. It reads only the published inputs and requires no network, keys or AI account.

## Findings

| Measure | Count |
|---|---:|
| S&P 500 numeric closes | 4,228 |
| Treasury rows | 4,385 |
| Treasury numeric yields | 4,204 |
| Treasury missing values, exactly matching FRED dot markers | 181 |
| Missing dates matching US federal holidays | 168 |
| Missing dates matching Good Friday | 11 |
| Other missing dates | 2 |
| Dates with numeric values in both series | 4,196 |
| Numeric S&P observations without numeric Treasury observations | 32 |
| Numeric Treasury observations without numeric S&P observations | 8 |

The two other blank dates are 2012-10-30 and 2018-12-05. Their specific nonpublication reasons were not independently verified. Holiday labels come from pandas calendar rules, not an authoritative audited FRED publication calendar.

The 32 S&P-only dates comprise 17 Columbus Day dates, 14 Veterans Day dates and 2026-10-23. The last date is absent entirely from the Treasury response; it is separate from the 181 explicit blanks. Its absence remains unresolved; do not assert a confirmed publication delay.

The eight Treasury-only dates are 2010-04-02, 2012-04-06, 2012-10-29, 2015-04-03, 2021-04-02, 2023-04-07, 2025-01-09 and 2026-04-03. Six are Good Fridays. This demonstrates differing observation coverage in both directions: 32 minus 8 equals 24, rather than simply 24 additional bond holidays.

## Agent 2 handoff

- Agent 1 remains acquisition-only in src/agent1/. Before implementing Agent 2, inspect the README component map and any existing src/agent2/ work; give it its own package and tests. No Agent 2 implementation or model is selected by this note.
- Join observations by date, never row position. An inner join of these snapshots gives 4,196 dates, but choosing that sample is a modelling decision, not an automatically approved rule.
- Preserve missing values in source snapshots. Never treat a blank yield as zero. Any forward-fill or exclusion rule must be explicit, justified, tested and confined to derived inputs; forward-fill would represent a stale observation, not a new yield. Never backward-fill from future information.
- Treasury DGS10 is a yield in percent, not a bond price or return. Yahoo ^GSPC is a price index, not an ETF or total-return index. These units require explicit factor definitions if used later.
- Current revised history and observation dates do not establish historical availability. Manifests mark publication timing unknown. Do not claim leakage-free historical tests or verified cutoff compliance merely because date joins succeed.
- Future modelling must respect the coursework cutoff, chronological validation and unchanged-price benchmark in AGENTS.md. This audit has no forecast, forecast benchmark or predictive-performance claim.
- LSEG desktop connectivity was verified previously, but .SPX history was permission-denied. The shared S&P snapshot uses Yahoo; this audit does not resolve LSEG entitlements.

## Context discovery and limits

Read PROJECT_STATE.md, follow this note and the original acquisition record, and inspect the code and manifests before relying on the results. GitHub publication does not automatically refresh an existing ChatGPT project's files or memory: retrieve the current repository files or provide this note and its linked evidence to that chat. Local clones must also fetch the published branch or merged main.

Sources inspected: project index, original acquisition record, FRED adapter, both shared CSVs/raw responses/manifests and Treasury quality report. No Drive research or live provider publication calendar was inspected. Findings remain attributable to Teammate (Agent 1). Next action: review this handoff before designing Agent 2; independently verify source calendars and timing where the selected method depends on them.


Validation on 26 October 2026: offline audit completed with all checksum and missing-marker assertions passing; python -m pytest -q reported 30 passed and 3 optional live tests skipped (19 dependency/test warnings). No live data calls were made.
