# Agent 1 implementation and acquisition test

- Contributor: Teammate (Agent 1), implemented with local Codex.
- Date: 25 October 2026.
- Status: implementation tested; no forecasting hypothesis or market choice adopted.
- Implementation snapshot: [cc37234](https://github.com/J111111111111111111/Agentic-Forecasting/commit/cc37234). Subsequent changes on this PR integrate existing team guidance and add this handoff record.
- Question: can the team reproducibly retrieve and inspect financial series through a common Python interface and CLI?

## Implementation and evidence

Yahoo, FRED and optional LSEG Workspace providers feed standardised CSV storage, versioned raw snapshots, provenance manifests and quality reports. Registry entries separate economic datasets from provider identifiers. Incremental updates record overlaps and revisions; frozen labels cannot be overwritten. Cutoff checks exclude known late rows and flag unknown availability. This is acquisition tooling, not a forecasting model.

Code: [service](../../src/agent1/service.py), [providers](../../src/agent1/providers/), [tests](../../tests/). Commands and installation: [README](../../README.md). Detailed run history, including initial failures and corrections: [DEMONSTRATION.md](../../DEMONSTRATION.md).

## Requested shared inputs

Both requests used 2010-01-01 through 2026-10-25 inclusive. The user explicitly authorised GitHub publication of these two snapshots and the implementation.

- [S&P 500 index snapshot](../../shared_data/2026-10-25/sp500_price/): Yahoo `^GSPC`, 4,228 numeric daily closes, 2010-01-04 through 2026-10-23, index points. No missing values or unexpected exchange-session gaps reported.
- [US 10-year Treasury yield snapshot](../../shared_data/2026-10-25/us_10y_yield/): FRED `DGS10`, 4,385 rows and 4,204 numeric values, last numeric observation 2026-10-22, percent. 181 missing values retained; 2026-10-23 absent; four relative jumps flagged for review.

Each folder contains data.csv, source.raw, manifest.json and quality.json. SHA-256 checks match the original saved data. Only the manifest raw path was made relative for portability. Credentials, logs, local environments, earlier downloads and LSEG diagnostic data are excluded. Reading these shared CSVs needs no API credentials; refreshes require the reader's own provider access.

## Checks, failures and limitations

28 offline tests pass; three live integrations are opt-in and skipped in the default run. Yahoo and FRED retrievals executed successfully. LSEG desktop authentication and an independent LSEG.L diagnostic request succeeded, while `.SPX` historical pricing failed with `TS.Interday.UserNotPermission.70112`. No instrument substitution occurred.

Testing corrected a holiday-boundary calendar issue and CSV float round-trip precision that initially caused false revision reports. Regression tests cover both. Original local runs were preserved; shared snapshots use the corrected implementation. Installed versions are recorded in requirements-lock.txt and manifests.

Publication timestamps are unknown and current-history revisions may differ from historical knowledge. These snapshots are not verified point-in-time inputs. FRED's release calendar has not been fully classified; suspicious moves are retained. Yahoo is unofficial. No model, factor, benchmark comparison, forecast or group adoption is claimed.

The relevant prior repository files inspected were AGENTS.md, PROJECT_STATE.md, README.md, .gitignore and the experiment template from origin/main at bb523cd. Existing team workflow files are retained. No Drive research was inspected or treated as a group conclusion.

## Teammate use

Read [shared_data/README.md](../../shared_data/README.md) for exact consumption paths and checksum verification. Use the CLI for new data. Keep snapshot versions fixed when comparing downstream experiments, investigate flagged observations, and establish publication/vintage evidence before cutoff-constrained forecasting. LSEG `.SPX` access remains an account-entitlement question for the university administrator.
