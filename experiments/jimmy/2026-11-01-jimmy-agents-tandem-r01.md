# Three-agent offline compatibility check

Author: Jimmy, assisted by local Codex. Date: 1 November 2026. Local evidence only; no group model decision or financial result.

Question: can Agent 1 snapshot output be loaded by Agent 2 and consumed by Agent 3 with a frozen Agent 2 state?

Inspected root/component instructions, PROJECT_STATE.md, README component contracts, Agent 1 service/storage/provenance/standardisation/cutoff implementation, Agent 2 snapshot/factor/model/demo interfaces, and Agent 3 fixture/operator and handoff tests. Baseline local commit: `278255703355b8aeaf68ef548c14540c6cf06094`; this is the tested implementation tree, not a claim that the local branch has pulled main's merge commit. GitHub separately confirmed PR 9 merged at `28850a3ebd68343bd5255e2dcac8eb1be16bd662`; no GitHub review submissions or comments were recorded when checked.

## Checks and results

`python -m pytest tests/agent1 tests/agent2 tests/agent3 -q -rs --basetemp .tmp/tandem-suite-20261101-r01` passed **111 tests**, skipped **12**, with **3,203 deprecation warnings**. Three live tests were disabled; nine optional LSEG tests lacked httpx/lseg-data in the test environment. The five earlier local synthetic partition tests are included in this count. No protected financial data were read by these tests.

An offline probe injected an artificial provider into the actual Agent 1 retrieval service. Six artificial daily prices passed standardisation, quality/cutoff checks, provenance hashing and versioned storage. Agent 2 loaded that exact CSV/manifest in strict mode and calculated five-session momentum (0.1). Three artificial fitted states (no-change, OLS, Ridge) were transferred through model-hash-bound synthetic approval fixtures into Agent 3. Each prediction matched Agent 2's direct calculation, passed Agent 3's independent arithmetic check and bundle integrity verification, and reproduced offline. All remained synthetic and unapproved for human submission.

The separate Agent 2 synthetic expanding and rolling demonstrations each reproduced 213 forecast records (three models, 71 common origins), six model/window specifications overall. These demonstrations test backtesting; the three-agent probe tests handoff compatibility. Its four artificial regression pairs are not an empirical, horizon-aligned training experiment, and no automatic model promotion/export or group approval is asserted.

## Reproduction and artifacts

Use the already installed Python 3.12 research environment with requirements-agent2-lock.txt dependencies. The default system Python lacked pytest; the existing research interpreter was reused without installing anything. Only its executable/packages were used; the separate Model 2 datasets were not opened.

Local probe: `.tmp/jimmy_agents_tandem_20261101_r01.py`. From the repository root, set PYTHONPATH to the repository and run:

```powershell
python .tmp/jimmy_agents_tandem_20261101_r01.py --output .tmp/tandem-NEW-RUN-ID
```

Existing evidence: `.tmp/tandem-20261101-r02/evidence.json`, with Agent 1 artifacts under `acquisition/`, three portable Agent 3 bundles under `runs/`, and the two Agent 2 reproduction bundles under `agent2_backtests/`. Keep these ignored artifacts locally. The first probe attempt under `r01` stopped because the probe tried to overwrite an immutable fixture JSON. The probe was corrected to create distinct model/approval/request files; the successful attempt used a fresh `r02` directory. No agent implementation changed and the failed attempt was preserved.

Limitations: mocked acquisition does not verify Yahoo/FRED/LSEG access, entitlement, real publication timing, revisions or empirical accuracy. Synthetic approval is not group approval. Validation/test values, existing market snapshots and Model 2 data remained closed. No network retrieval, forecast submission or publication occurred. Known NumPy/pandas/calendar deprecation warnings remain unresolved.

Next action: preserve this software compatibility evidence for peer review if publication is authorised. A live end-to-end market run requires an explicit acquisition scope and eligible publication/revision evidence, plus approval of an exact frozen model. Existing unknown-availability histories are not automatically eligible for Agent 3.
