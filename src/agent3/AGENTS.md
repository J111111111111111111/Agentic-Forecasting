# Agent 3 - forecast operator

- Follow the root instructions. Implementation contributor: Jimmy (`jimmy`).
- Execute only the exact frozen specification named by an approval record. Never select a model, fit coefficients, tune parameters, silently substitute data or create group approval.
- Read Agent 1 CSV/manifest snapshots only with explicit input authorisation and verified hashes. Do not read validation/test/protected/holdout paths. No automatic network retrieval or credentials are needed here.
- Reject unknown historical availability, missing revision evidence, late observations/publications, invalid units, stale features and unfinished daily bars. Recording time alone is not publication evidence.
- Keep synthetic software demonstrations visibly separate from approved forecasts. Demo approval fixtures are not human/group decisions.
- Save immutable, independently checked calculations, unchanged-price benchmark, source/code hashes and reproduction artifacts. The final point still requires human review before submission.
- Run offline tests and a synthetic CLI demonstration before publication. Publish only the requested implementation/evidence; preserve unrelated local work and all original snapshots.
