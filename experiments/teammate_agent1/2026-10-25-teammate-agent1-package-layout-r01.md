# Agent 1 package separation

- Contributor: Teammate (Agent 1), with local Codex.
- Date: 25 October 2026.
- Type: repository organisation and handoff; no forecasting experiment.
- Baseline: main at `87a106d` (includes Agent 1 PR #4 and the separate collaboration fixture).
- Request: make Agent 1 identifiable so future Agent 2 files cannot be confused with its modules.

## Change

The acquisition implementation moves from the top level of `src/` into `src/agent1/`, including its providers. Tests move into `tests/agent1/`. Internal relative imports remain local to Agent 1; test imports, patch targets, documentation links and the installed `agent1` entry point use the explicit package. `src/cli.py` remains a thin backwards-compatible launcher for earlier documented commands; old top-level Python API imports are replaced by `src.agent1.*`.

Root instructions and the README component map require separate packages/tests and documented contracts for future agents. `src/agent1/AGENTS.md` scopes acquisition responsibilities. Agent 2 is not implemented or assigned a method here. Contributor files, the connection smoke test, registry contents, provider behaviour and shared snapshot bytes are preserved.

## Verification

Run `python -m pytest -q` from the repository root. Tests include subprocess execution of both `python -m src.agent1.cli ... list` and the legacy `python -m src.cli ... list`. Reinstall the editable package to refresh the `agent1` console script, then run `agent1 list`. Check the shared-data manifest hashes and confirm no diff in contributor files or snapshots relative to the baseline.

Executed results: **30 passed, 3 optional live tests skipped**. The refreshed `agent1 list` command succeeded. All four shared CSV/raw hashes match their manifests, and shared snapshot files, contributor files and the smoke test have no changes relative to the baseline. No network data retrieval was needed for this package-only change.

The [original acquisition record](2026-10-25-teammate-agent1-agent1-acquisition-r01.md) remains the source of retrieval evidence. Its current-code links now resolve to the agent-specific package; its immutable original commit link is retained. This change does not alter the original unknown-availability or LSEG entitlement limitations.
