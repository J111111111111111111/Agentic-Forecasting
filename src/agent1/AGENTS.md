# Agent 1 — financial data acquisition

This package owns the Yahoo, FRED and LSEG provider adapters, dataset registry access, standardisation, quality/cutoff checks, provenance and versioned storage.

- Entry point: `python -m src.agent1.cli` from the repository root, or the installed `agent1` command.
- Imports must identify the agent: `from src.agent1.storage import Storage`. Internal imports within this package may remain relative.
- Tests belong in `tests/agent1/`; run the full suite with `python -m pytest` before publishing changes.
- Configuration remains at `config/datasets.json`. Local outputs remain under `data/`; published snapshots remain under `shared_data/`. Do not relocate or rewrite existing snapshots as part of a code-layout change.
- Preserve source identifiers, units, missing values, revisions, provenance and unknown publication availability. Do not build factors, select forecasting models or generate forecasts in this package.
- Agent 2 must have its own `src/agent2/` package and tests; its `storage.py` must not replace this one. Do not create a placeholder Agent 2 implementation here.
- Follow the root AGENTS.md for team workflow, privacy, evidence and publication rules.
