# Methods Library v1.0.0

Prepared by Jimmy with local Codex, 26 October 2026. Publication is not group approval.

This library has 18 academic references, a discovery catalogue of statistical/ML/validation topics, and separate method cards. The executable V1 models are **no-change, OLS and Ridge**. The other families are research topics, not implemented tools.

Start with `python -m src.agent2.cli methods search "walk"` or `methods references`. Cards state assumptions, equations, source-review scope, code entry, limitations and review status. `catalogue.json` preserves DOI-registration metadata separately from the requested edition/year. A successful metadata lookup is not full-text review.

## Review scope

- REF-001: designated online sections of chapters 5 and 7 inspected. Not the entire textbook.
- REF-013, REF-014, REF-015, REF-018: abstracts/author or institutional repository descriptions inspected. Not the complete papers.
- Other books/papers: bibliographic, publisher or author landing-page checks only; relevant full text remains unreviewed. Crossref registration records supplement metadata checks.
- Ridge's implemented objective is checked against the [official implementation documentation](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html). Its listed textbooks are background catalogue entries, not falsely claimed chapter reviews.
- No copyrighted book PDFs, chat histories or credentials are included. Links and independently written notes only.

## Files and version control

`catalogue.json` holds sources; `cards/` holds method cards; `topics.json` lists future coverage; `sources/access_log.md` records actual access; `access_requests.md` identifies gaps; `pending_review/` holds proposals; `approvals/` holds exact-version acceptance records; `CHANGELOG.md` tracks releases.

GitHub is the canonical versioned copy. The Drive release is a labelled snapshot with checksums and a link to the PR/commit. Drive edits do not silently update executable method knowledge; propose a reviewed GitHub change.

Shared location: [team Drive Methods Library]([internal-link-redacted]). Release v1.0.0 is prepared for that folder; actual upload status is reported in the publication handoff.

## Adding knowledge

Search first. If there is a gap, inspect a legitimate original source and prepare an original proposal including `id`, `name`, `why_needed`, `references`, `limitations`, `proposed_changes`, plus the full card schema for an executable reference. Run `methods propose proposal.json`. A human then reviews the exact pending file/hash and deliberately runs `methods approve PATH --reviewer NAME --sha256 HASH --human-confirmed`. Review commands never execute automatically. Existing cards are preserved; corrections get distinct versioned IDs. Record approvals and a changelog in the same reviewed PR.

Initial cards are source-grounded implementation guidance with peer review pending. They are not group-adopted economic findings. Model approval is entirely separate: Agent 2 cannot write an official forecast configuration.

## Selection guidance

Begin with the benchmark and a simple, economically justified factor model. Choose the horizon and chronological evaluation protocol before examining errors. Keep an inventory of specifications tried. Use rolling-window comparisons as predeclared sensitivity, not as an opportunity to select the best reported sample. Complex families need appropriate sample size, implementation tests and source review before execution support is claimed.
