# Agent 2 - quantitative research

Owner of this implementation: Jimmy (`jimmy`). Other researchers retain independent hypotheses.

- Read the root AGENTS.md, PROJECT_STATE.md, README and methods_library/README.md.
- Use `python -m src.agent2.cli`. Natural-language requests produce proposed plans; an explicit configuration executes calculations. Codex supplies the research/critique loop; no hidden LLM service is called.
- Never open protected validation/test datasets. Require explicit training-only input authorisation and fixed snapshot checksums before loading. Synthetic software fixtures are permitted and are never financial evidence.
- Use exact Agent 1 CSV and manifest versions. Never use its mutable latest pointer for research. Do not modify Agent 1 or original snapshots.
- Explain observation time, availability time, assumed lags and revision uncertainty. Exploratory timing assumptions are not point-in-time verification.
- Record failed origins, common comparison samples, all attempted specifications and results. Never tune on protected periods.
- New methods/sources go to pending_review. Human approval must name the exact content hash. Publication does not make a method trusted or a model group-adopted.
- Do not promote official models, create forecasts for submission, or merge a PR. Agent 3 and group approval remain separate.
- Run offline tests in tests/agent2 and the existing Agent 1 suite. Keep live provider tests disabled.
