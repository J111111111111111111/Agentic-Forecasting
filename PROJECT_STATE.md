# Published research paths

This is a flexible, evidence-linked index of the team's published research. It helps contributors discover relevant work, inspect its reasoning, and explore alternatives independently. It is not a strict table, an approved roadmap, or a requirement to follow an existing approach. Inclusion does not mean a result is correct, validated, or group-adopted.

GitHub is the source of truth for code, notebooks, tests, and technical experiments. The team's [Google Drive]([internal-link-redacted]) holds research notes, formal decisions, and report/presentation materials; the [Research Register]([internal-link-redacted]) provides structured research records. These are navigation links, not a claim that their contents have been reviewed or synchronised here. Separate local Codex projects share only work that has actually been published and retrieved.

## Current evidence and scope

As of 24 October 2026, inspection of repository baseline [ae33a3b](https://github.com/J111111111111111111/Agentic-Forecasting/commit/ae33a3b) found workflow scaffolding, an experiment-record template, and a connection smoke test, but no substantive forecasting experiment notes. This statement covers that repository revision only, not other branches, unpublished local work, or uninspected Drive records.

- [Local workflow setup, PR #1](https://github.com/J111111111111111111/Agentic-Forecasting/pull/1): repository setup published under Teammate (Agent 1), with [contributor guidance](AGENTS.md) and an [experiment-record template](experiments/RECORD_TEMPLATE.md). This is coordination infrastructure, not a research finding or market-selection decision.
- [Connection smoke test](src/connection_smoke_test.py): defines an unchanged-price function and a simple assertion using a synthetic input. It retrieves no market data and provides no forecasting-performance evidence. Source inspection is not evidence of a fresh execution; no new run result is asserted here.

S&P 500 remains a candidate, not a formally selected market. No forecasting research path or group-adopted research conclusion is established by the scaffolding above.

## Adding and connecting research paths

### Agent 3 frozen-model operator - Jimmy, 29 October 2026

[Implementation and offline evidence](experiments/jimmy/2026-10-29-jimmy-agent3-implementation-r01.md): a separate operator executes an explicitly approved frozen no-change/OLS/Ridge state with strict input hashes, publication/cutoff checks, an unchanged-price benchmark, independent arithmetic and immutable reproduction records. It reuses Agent 2's factor/state interfaces without changing Agent 1 or Agent 2. Evidence is synthetic software testing, not a submitted forecast or forecasting-performance result. Approval attestation and verified inference inputs are still required; no market/model is group-adopted by this implementation.

### Agent 2 research implementation - Jimmy, 26 October 2026

[Implementation and software evidence](experiments/jimmy/2026-10-26-jimmy-agent2-implementation-r01.md): separate quantitative package with no-change/OLS/Ridge, causal factors, explicit-origin walk-forward evaluation, timestamp and checksum checks, immutable run records and a [Methods Library](methods_library/README.md) containing 18 references with scoped review/access statuses. Seeded synthetic demonstrations check the implementation only; they establish no forecasting advantage. [EXP-001](experiments/jimmy/EXP-001/README.md) is blocked pending explicitly authorised training-only inputs; validation/test datasets and the separate Model 2 collection remain unused. No market, factor or official model is group-adopted. This supplements the Agent 1 teammate's Agent 1 acquisition/package paths rather than replacing their findings or limitations.

### Agent 1 acquisition implementation — Teammate (Agent 1), 25 October 2026

The [package-separation follow-up](experiments/teammate_agent1/2026-10-25-teammate-agent1-agent1-package-layout-r01.md) places this implementation under `src/agent1/` with tests under `tests/agent1/`, so future agents have independent module names. It changes organisation and entry points, not research results or snapshot contents.

[Implementation and acquisition record](experiments/teammate_agent1/2026-10-25-teammate-agent1-agent1-acquisition-r01.md): shared Yahoo/FRED/LSEG tooling with 28 passing offline tests, successful live Yahoo/FRED downloads and [two explicitly shared research snapshots](shared_data/README.md). LSEG connectivity works for a diagnostic instrument, but `.SPX` pricing permission was denied. Publication availability remains unknown; this is acquisition evidence, not a forecasting result, market selection or group-adopted method. See the linked record, manifests and quality reports for limitations and exact input versions.

Use short narrative entries, bullets, or topic sections as the work develops. Group by question, contributor, method, or relationships between experiments when that makes discovery easier. There is no mandatory table or fixed entry schema; this index does not replace the Research Register's format or the detailed experiment records.

For each published path, give readers enough context to understand who investigated what, what was found or remains uncertain, and where the evidence lives. Useful details include:

- Contributor, research question or competing hypothesis, market, and date or last update.
- A concise finding that separates observed results, calculations, assumptions, and interpretation; include useful failures and limitations.
- Links to experiment notes, exact code/notebook commits, input provenance and permitted frozen data, outputs, reproducible commands, and validation or benchmark comparisons. Prefer immutable commit links for claims tied to a particular run. Mark missing evidence explicitly.
- Related original experiments, replications, corrections, extensions, and disagreements, explaining what changed and why. Retain access to earlier versions and failed attempts rather than replacing their history with only the latest success.
- Open questions or possible next investigations as options, not assigned work or an approved direction.

Where a status is useful, use Exploring, Proposed, Checked, Group-adopted, or Rejected and explain its evidence. Use Group-adopted only with a link to explicit group approval. A rejected hypothesis or failed attempt remains worth indexing; a merged PR alone does not confer group adoption.

## Reading and maintaining the index

Follow relevant links into the actual experiment, code, provenance, and validation before relying on a summary. Check whether a method was applied correctly and whether a conclusion follows from its evidence. Missing evidence, suspected errors, and conflicting results are reasons to investigate, not reasons to silently discard a contributor's work.

Independent replication or improvement should use a separate branch and a new attributed experiment record, preserve the original version, and compare outcomes under documented conditions. Link the follow-up to its source experiment and describe unresolved differences honestly.

Proactively suggest preserving significant progress, including useful failures, corrections, methodological insights, and consequential disagreements. Prepare the attributed content and proposed destination for review, but never push, open or update a PR, edit this shared index, or publish to Drive without explicit approval for that scope. A direct request for a specific publication counts as approval for that scope; reaching a milestone alone does not. Local drafts can be retained while approval is pending. After authorised publication, verify the published content and provide its links.

### Calendar audit and Agent 2 handoff — Teammate (Agent 1), 26 October 2026

[Reproducible audit and handoff](experiments/teammate_agent1/2026-10-26-teammate-agent1-sp500-treasury-calendar-r01.md): the 181 Treasury blanks exactly match source missing markers; 179 match federal holidays or Good Friday, with two other dates unclassified. S&P has 32 numeric dates absent from Treasury, and Treasury has eight absent from S&P, explaining the net 24-observation difference. There are 4,196 common numeric dates. Join by date; preserve raw blanks and explicitly justify any derived missing-data treatment. Calendar matches do not verify publication timing or point-in-time availability. This is acquisition evidence, not a model choice or group decision. The note links an offline checksum-verifying audit and explains how future Codex/ChatGPT work should retrieve this context.
