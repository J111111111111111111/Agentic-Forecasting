# Freeze and submission evidence checklist

All boxes start unchecked. Record an evidence path, reviewer and date before marking an item complete.

## At model freeze

- [ ] Record explicit group choice of market, method and one or two factors, plus approval attribution/date.
- [ ] Record target, horizon, units, formulas, economic rationale, expected relationships and failure conditions.
- [ ] Record the exact code commit and all required contributor/shared modules; preserve original authors.
- [ ] Freeze fitted model/state, coefficients, hyperparameters and preprocessing; hash every required input/output.
- [ ] Inventory source identifiers, observation dates, publication/availability evidence, retrieval times, vintages/revisions and missing-data treatment. Disclose unknown historical availability honestly.
- [ ] Verify every submitted input was available by 2026-11-13T12:00:00Z. Do not use post-cutoff daily automation inputs or outcomes to revise the submitted forecast.
- [ ] Preserve chronological split/origin definitions, exposure history, benchmark comparisons, sensitivity results and known failures. Link existing evidence without reopening protected partitions.
- [ ] Confirm which metrics the coursework actually requires and their formulas/units. Keep APE%, MAPE and MASE distinct.
- [ ] Save the exact forecast for 2026-11-20, its actual issue time, benchmark and independent calculation/check. Never backdate it.

## Add after freeze, without changing the model

- [ ] Final report PDF and editable source, including clickable GitHub repository link and immutable release commit link.
- [ ] Reproduction instructions: Python version, pinned dependency versions, exact offline commands, expected outputs and tolerances.
- [ ] Selected source code, fitted state, eligible frozen inputs and provenance/quality manifests, subject to redistribution permission.
- [ ] Agent execution evidence: source inspection/retrieval, calculation tool, proposed approach, checks, errors and corrections. Use curated research records, not private chat exports.
- [ ] Existing evaluation results, benchmark tables, figures and documented limitations with evidence links.
- [ ] Reviewer sign-off and actual reproduction result from a clean checkout without a live AI account. Record failures; do not invent a pass.
- [ ] Complete release_manifest.json with repository-relative paths, roles, SHA256 hashes and approval metadata. No absolute machine paths or secrets.
- [ ] Check the report's repository/commit links and all required contents using assessor-equivalent access. Record access verification; do not change repository visibility without owner approval.
- [ ] Obtain publication approval for the exact selected files; publish via a reviewed PR. Another member reviews before merge.

Do not bulk-add the working tree, upload entire data/log directories or silently replace original evidence. If data cannot be redistributed, document the restriction and agree an authorised assessor-access route; retrieval instructions alone do not guarantee reproducibility.
