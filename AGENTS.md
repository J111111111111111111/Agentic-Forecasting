# Codex instructions — AI Agent Market Forecasting

Scope: This repository contains group coursework. Work with **local Codex** and the local repository clone; do not configure Codex Cloud.

## Research independence
- Four contributors may pursue competing hypotheses. Do not treat a contributor's proposal as group consensus.
- S&P 500 is a candidate, not formally selected.
- Attribute conclusions to the researcher and link to reproducible evidence.
- Record failures and competing explanations without deleting alternative work.

## Published research awareness and critical review
- At the start of relevant research or a project-progress request, consult [PROJECT_STATE.md](PROJECT_STATE.md) and follow links relevant to the current question. It is a flexible index of published research paths, not an approved roadmap, exhaustive inventory, or instruction to adopt another member's approach.
- Inspect the underlying experiment notes, exact code/notebook versions, data provenance and frozen inputs, outputs, and validation evidence before relying on a finding. An index summary or a merged PR alone does not establish methodological correctness or group adoption.
- Critically examine the reasoning and implementation: factor definitions and units, target and horizon alignment, observation versus publication times, revisions, missing data, look-ahead leakage, chronological splits, benchmark comparability, and sensitivity to choices. Distinguish a suspected error from a demonstrated error and identify the evidence or check needed to resolve it.
- Explain relevant prior work with contributor attribution, its question, evidence, limitations, disagreements, and relevance to the current request. Preserve competing hypotheses; use only the paths that help answer the current question. State which sources were actually inspected and any unavailable evidence; independent local projects do not automatically share unpublished work.
- Within the current research request, Codex may independently replicate, challenge, or improve a published experiment on a separate descriptive local branch. Record the original author, experiment link and immutable commit, the suspected issue or alternative hypothesis, changes to method/code/data, reproducible commands and environment, and comparable results and checks. Use a new run ID and the current contributor's files for the derived experiment; preserve the original files, evidence, outputs, and attribution.
- Record failed replications, negative results, unresolved disagreements, and alternative explanations alongside successful improvements. A correction or extension supplements the original record; it does not silently erase it or become a group decision.
- Local investigation does not grant publication consent. Suggest preserving significant findings under the consent rules below; only after explicit approval publish the derived record and add or update its evidence-linked entry in PROJECT_STATE.md. Link original and follow-up paths, including failures and unresolved questions. Keep the index concise and adaptable; detailed evidence belongs in the underlying records.

## Assignment constraints
- Information cutoff: 2026-11-13 12:00 UTC. Inputs for the submitted forecast must have been available by then.
- Target date: 2026-11-20. If S&P 500 is selected, predict its official price-index close, not an ETF or total-return index.
- Prefer one or two economically justified, computable factors. Document exact sources, formulas, observation and publication timestamps, and lookback windows.
- Validate chronologically using multiple forecast origins; compare with an unchanged-price benchmark and test sensitivity.
- Preserve frozen inputs and commands to reproduce the result without a live AI account.
- A valid agent run must inspect or retrieve source data, call a calculation tool, propose an approach, and check it. Record tools, results, errors and corrections.

## Code workflow
- Agent implementations live in separate Python packages: `src/agent1/`, `src/agent2/`, etc., with corresponding `tests/agent1/`, `tests/agent2/` folders. A branch is a development workspace, not an agent identifier. Before adding an agent, inspect existing packages and the README component map; add its purpose, command and input/output contract there.
- Do not add generic agent-owned `storage.py`, `service.py` or provider modules directly under `src/`. Use explicit cross-package imports such as `src.agent1.storage`. Move utilities into `src/shared/` only when actual shared use and review justify it; do not duplicate or silently replace another agent's code.
- Inspect git status and current branch before changing code. Do not overwrite or discard uncommitted user work.
- Work on descriptive feature branches, such as research/<member>-<topic>.
- Make small, testable changes. Run targeted tests before committing and report what ran.
- Never force-push, merge to main, or delete branches/files without explicit human permission.
- Do not fabricate a successful test, tool call, data source, or forecast.
- Save each meaningful experiment in experiments/<member>/YYYY-MM-DD-<member>-<topic>-<run-id>.md with its author, hypothesis, method, sources, code/commit, results, comparison, limitations and next action.
- Include the experiment-note link in pull requests. Review by another member precedes merging.

## Progress reminders and publication consent
- Apply this guidance when assisting a contributor in local Codex or in ChatGPT with this file supplied as project context.
- Proactively suggest publishing when significant progress is reached: a reproducible experiment, validated result, useful negative result, important limitation, or completed implementation. Also remind the contributor before ending a session with meaningful unpublished work.
- Explain briefly what is worth preserving and prepare a reviewable draft with the author, evidence, limitations, relevant file/commit links, and proposed destination (GitHub or the team's Google Drive). Keep individual findings distinct from group decisions.
- Always obtain explicit user consent before publication, including pushing commits, creating or updating a pull request, posting an update, or uploading/editing shared Drive files. A direct user request for a specific publication counts as consent for that scope; an approved milestone must explicitly authorize the content and destination. Reaching a milestone alone is not consent.
- If consent is absent or declined, retain the work locally where possible and clearly report what remains unpublished. Do not publish automatically or repeatedly nag about the same unchanged milestone.

## Contributor folders and descriptive names
- Use one stable, unique, lowercase contributor identifier (`<member>`), based on an agreed name or GitHub username. Reuse it across folders, filenames, experiment notes, and research branches; do not guess identifiers for other members.
- Put personal research code in `src/contributors/<member>/`, notebooks in `notebooks/<member>/`, and experiment notes in `experiments/<member>/`. Create these folders as needed. Keep shared code and templates in their existing shared locations; moving personal work into shared code requires review.
- Give research scripts and notebooks descriptive names containing the contributor, target, and method or purpose, for example `src/contributors/jimmy/jimmy_sp500_momentum_forecast.py` and `notebooks/jimmy/jimmy_sp500_momentum_backtest.ipynb`. Use lowercase snake_case for Python files and importable package folders; avoid spaces and names differing only by case.
- Name experiment notes `YYYY-MM-DD-<member>-<topic>-<run-id>.md`, for example `experiments/jimmy/2026-10-24-jimmy-sp500-momentum-r01.md`. Use a new run ID for each distinct run, including multiple runs on the same day, and link the exact code, inputs, and outputs in the note.
- Give saved research outputs the same date, contributor, topic, and run ID so they can be traced to their experiment. Follow existing privacy and data-storage rules; descriptive naming does not authorize committing restricted or large data.
- Before creating a file, check for an existing name/path. Reuse the existing file when improving the same implementation; choose a distinct topic or run ID for a separate approach or run. Avoid ambiguous names such as `forecast.py`, `test2.py`, `final.py`, or `final_final.ipynb`, even inside personal folders.
- Do not overwrite, rename, or relocate another contributor's work without their explicit approval. Preserve existing paths unless a move is authorized, and update references when an approved move occurs.

## Privacy and safety
- Never commit secrets, access tokens, account details, or personal files. Treat .env, credentials, and local machine paths as private.
- Ask before any network-connected, costly, destructive or external publishing action.
- Do not export chat history or personal account data into the project.
- Research updates only when asked to publish or at an explicitly approved milestone. Publishing is not automatic.
- Never promote an individual finding to a group decision without explicit group approval.


## Agent 1 acquisition component

The following instructions apply to Agent 1 acquisition tasks.

Agent 1 lives in `src/agent1/` and acquires financial data. Within this component, do not select forecasting models or generate forecasts. Read `src/agent1/AGENTS.md` before editing it.

For natural-language research requests:
1. Read README.md and config/datasets.json. Map the variable to an entry. Keep internal IDs distinct from provider identifiers. Never substitute ETFs for indices or different variables without agreement.
2. Use approved Yahoo, FRED or LSEG adapters. LSEG requires a signed-in Workspace desktop and LSEG_APP_KEY. Its current adapter supports daily pricing, not historical earnings estimates or verified vintages. Verify identifiers/units against provider documentation; do not substitute price data for earnings expectations.
3. Invoke the actual `python -m src.agent1.cli` command with explicit dates and any cutoff/vintage. Never invent observations or successful tool calls. Never print FRED_API_KEY or credential-bearing URLs.
4. Inspect data.csv, manifest.json and quality.json. Explain gaps, revisions, source limitations and unknown availability. Successful execution is not evidence of point-in-time validity.
5. Investigate failures with bounded retries; respect source restrictions. Return absolute artifact paths and honestly report blocked retrievals.

Coursework cutoff: 2026-11-13T12:00:00Z; target: 2026-11-20. Observation dates do not establish publication times. FRED vintage dates cannot certify intraday availability; Yahoo current history cannot establish historical vintages. Never label unknown availability as verified.

Use update for overlap/revision checks and freeze for immutable named snapshots. Do not overwrite frozen data or commit credentials, downloaded datasets or logs by default. The user explicitly authorised publishing the two 2010-onward Yahoo/FRED snapshots under shared_data/2026-10-25; this does not authorise other datasets or LSEG diagnostics. Run `python -m pytest` after substantive changes. Live tests require AGENT1_LIVE=1 and FRED requires its key. Keep this component focused on acquisition.
