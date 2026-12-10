# Jimmy S&P stagewise absolute-loss and Huber restart r12



Author: Jimmy, assisted by local Codex. Local exploratory comparison only. No final model choice, group approval, publication, submitted forecast or Agent 3 execution.



## Hypothesis and prespecification

Changing squared return loss to percentage-weighted absolute loss or fixed-threshold Huber might improve forecast APE using unchanged five-session fractional momentum. Compare unchanged price and original Ridge(alpha=1), plus Huber alpha=0 penalty control. Preserve competing explanations: drift/intercept effects, reversal, noise, regime instability and loss mismatch. Huber is not MAPE optimisation.



Fresh computation, not fresh exposure: all historical partitions have been examined in prior studies. Interrupted r11 pooled training/validation attempt and its code/tests/protocol/access record remain preserved. No financial outputs or states from r11 are used. Validation is stage-separated but cannot be described as unseen. Final20 stays CLOSED in this task, including its saved outcome bundles.



Inspected AGENTS.md, PROJECT_STATE.md, README component map, Jimmy original partition/training notes and current exact loader/backtesting/models/metrics/factor implementation, r10 source review/register, existing frozen validation pattern, prior r11 implementation (solver inspection only), Methods Library README/approvals (no approvals exist), Teammate (Agent 1) acquisition record and Jimmy Agent2 implementation record. No network retrieval or shared Drive access performed. Primary-source links remain recorded in r10; they establish capability, not performance. the Agent 1 teammate's MAPE-fitted drift at immutable 65d3e69990e96707c38a3c257960ee12ae512265 is prior attributed work; its raw inputs/full output bundle remain unavailable in this review, so no cross-sample performance ranking is made. This is a one-factor extension of the weighted-absolute-loss idea, not a claim to invent MAPE drift.



Original acquisition is the Agent 1 teammate's Yahoo ^GSPC Close, index points, retrieved 2026-10-25; partition source baseline46c0d97e01221714f351fcf94f1a230fd6a9525b. Working baseline278255703355b8aeaf68ef548c14540c6cf06094; branch research/jimmy-sp500-stagewise-absolute-huber-r12. New uncommitted code hashes are in protocol.json. Separate contributor implementation does not register/bypass an executable Methods Library approval or alter shared model code.



Protocol saved before computation in data/research/jimmy/2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12/protocol.json with checksum. Fixed settings and environment are recorded there. NumPy solvers copied into the independent r12 module after inspection; no r11 driver/state is executed. SciPy/sklearn unavailable. Weighted absolute loss sum|f-y|/(1+y), unpenalised intercept/slope, matured training weights only. APE=100|f-y|/(1+y), independently checked against price-level arithmetic at every forecast. Huber objective sum rho_delta(y-a-bz)+alpha*b²/2, delta=.01 fractional return, rho=.5r² within threshold else delta*(|r|-delta/2). Alpha1 primary and0 control; fixed scale, not sklearn estimated-scale Huber. Feature centring/population SD learned on eligible training only. LAD global profile gap<=1e-11; Huber gradient max<=1e-10 with monotonic IRLS. Settings not chosen by held-out errors.



Friday12UTC -> following Friday official price-index close; exact holiday targets excluded. Baseline latest available close, ordinarily Thursday. Momentum P_latest/P_5_sessions_earlier-1. Availability assumed one hour after XNYS close; historical publication/finalisation/revisions unverified. Current-history snapshot cannot establish point-in-time validity. Coursework cutoff2026-11-13T12UTC and target2026-11-20 remain constraints, not an executed forecast.



## Stage1 training (completed before validation access)

Only original first60% snapshot loaded:2536 rows,2010-01-04..2020-01-30. Expanding weekly refits, min52 matured labels.256 matched origins2015-01-02..2020-01-17. Original unchanged and Ridge MAPE reproduced within1e-8 percentage points. No model failures. Exclusions and every fit/scaler/latest matured label preserved in training_results.json. Models frozen using only labels matured by2020-01-30T23:59:59Z; crossing-boundary labels excluded. training_complete.json seals result/state hashes before validation.



|Model|MAPE %|RMSE index points|Max APE %|APE>5%|

|---|---:|---:|---:|---:|

|huber0|1.412628103|48.553465|10.269399|7|

|huber1|1.412606347|48.553357|10.268575|7|

|mape_lad|1.417349595|48.664617|10.111725|8|

|no_change|1.433840548|48.611628|9.679631|7|

|ridge|1.410402181|48.268542|10.186468|7|



All candidates lower average error than unchanged but none beats Ridge's training MAPE. Full prespecified gates and paired intervals are in training_results.json; gates remain unchanged. Primary paired circular block8 CI, sensitivities4/13,2000 resamples seed20261101. Yearly results and tail quantiles retained. These intervals assume approximate dependence/stability, do not correct multiple comparisons and do not establish independent predictive skill.



## Verification and commands

Four meaningful synthetic tests passed before preparation/training: asymmetric MAPE weighting and arithmetic identity, LAD exhaustive pair-vertex optimum/known line, independent Huber gradient/outlier response, invalid returns and unmatured-label exclusion. NumPy calendar timedelta deprecation warning retained. Initial branch creation hit sandbox permission denial; authorised local branch succeeded with escalation. Preparation and training process lifetimes briefly overlapped; training verifies completed immutable protocol before loading; no validation access occurred. No prior evidence deleted.



Use Python3.12 with recorded NumPy/pandas/exchange_calendars versions, no live AI account required. From repo root:

```powershell

python -m pytest tests/agent2/test_jimmy_sp500_stagewise_absolute_huber_r12.py -q

python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 prepare

python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 training

python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 validation

python -m src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 refit

```

For reproduction preserve existing evidence and use a distinct ROOT/run ID in a reviewed copy; exclusive JSON creation refuses overwriting completed runs. Training/config/engine hashes and environment are in protocol; validation hash recorded only at separate access. Input data remain local under existing data paths. Exact new source: src/contributors/jimmy/jimmy_sp500_stagewise_absolute_huber_r12.py. Outputs: data/research/jimmy/2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12/.



## Stage2 validation

Pending at the time this training record was written. Next: evaluate frozen training states on next20% only, without refits/tuning, to distinguish training behaviour from later-period stability.



## Stage3 combined development refit

Pending stage2 documentation. First80% unchanged-settings refit only; no independent evaluation claim.



## Publication draft and next action

Proposed destination, only with later explicit consent: GitHub contributor code/tests and this attributed note, with exact artifact hashes, limitations and failed gates; datasets/output uploads require separately scoped consent. Everything remains local/unpublished; no shared PROJECT_STATE edit. Peer review would preserve a reproducible loss-comparison result, not a group decision. No final20 access authorised here.



### Separate validation results (saved before combined refit)



167 identical origins; coefficients/scaling remained frozen from training. No fit was performed. Validation input hash and frozen-state hash recorded in validation_results.json. Prior exposure prevents an independent-holdout claim.



|Model|MAPE %|RMSE points|Max APE %|>5%|Block8 paired95 CI vs unchanged|All gates pass?|

|---|---:|---:|---:|---:|---|---|

|huber0|2.287594493|116.471636|14.709545|18|[-0.1155885619474802, 0.035998819680324486]|False|

|huber1|2.287535624|116.470601|14.709376|18|[-0.11558621271552298, 0.03588017749610855]|False|

|mape_lad|2.282295028|116.193523|14.631541|18|[-0.10720704240680647, 0.016997573157137978]|False|

|no_change|2.328969741|115.804223|14.183440|19|[0.0, 0.0]|False|

|ridge|2.318535901|116.151957|14.518771|19|[-0.06847699452452025, 0.05285988640483574]|False|



Weighted absolute and fixed Huber lower validation MAPE compared with both references; this ordering reverses their training ranking against Ridge. Check individual gates rather than treating average improvement as acceptance. This can reflect regime differences or sampling noise; exposed validation cannot establish prospective superiority. No settings changed and no winner selected. Year-by-year stability and sensitivity intervals are fully retained in the JSON.



Next: unchanged-settings first80% development refit, only after this separate validation documentation. It is a fitted-state collection, not another independent evaluation.



### Stage3 completed: combined development refit

First80%: 3382 daily rows, original training plus validation only. 676 matured direct-horizon labels; latest availability 2023-06-09 21:00:00+00:00. All five unchanged specifications refitted once and saved in combined_development_refit.json. This is not independent evaluation and supplies no new performance score. Stage1 freeze used 508 labels, latest 2020-01-24 22:00:00+00:00. All previous records preserved. Final test CSV, manifest and old final-test result bundles were not opened in this restart.



### Stability and interpretation

167 matched validation origins. Training absolute-loss MAPE is worse than Ridge, while validation is lower by about0.03624 percentage points. Validation paired block8 interval versus Ridge is [-0.070505,-0.002857] percentage points; Huber1 versus Ridge [-0.059911,0.002337]. The first excludes zero descriptively, but primary gates versus unchanged still fail; exposed periods and multiple specifications preclude a strong superiority claim. Do not replace the failed gates using this comparator.



Annual ordering is inconsistent: absolute loss beats unchanged in validation2020/2021/2023 but loses in2022 (3.118002% versus3.079966%); Huber1 also loses in2022 (3.134596%). Absolute loss loses to Ridge in2023 (1.588629% versus1.584697%). Training absolute loss loses to Ridge in2015/2017/2018/partial2020 and improves in2016/2019. Short partial years are especially weak evidence. Both new primary candidates have validation maximum errors worse than unchanged (14.631541%/14.709376% versus14.183440%) and slightly larger RMSE. Huber alpha0 and1 are very close, suggesting this penalty difference has little effect here; no tuning follows.



Seven synthetic/boundary tests passed after adding protected-loader rejection before CSV reads, validation refusal without completed training, and fixed-state scoring without fit. One calendar timedelta deprecation warning; validation/refit emit the same warning. No convergence failures or origin omissions were hidden. Refit completed without settings changes. integrity.json hashes stage outputs; supplementary_source_hashes.json additionally pins imported bootstrap helper, tests and r10 source records. Original code hashes are in protocol.json. Working files are uncommitted, so immutable baseline plus exact file hashes identify this implementation; no commit publication claimed.



### Final status and review draft

Training complete; separate frozen validation complete; unchanged-settings combined development refit complete. Final20 CLOSED for this task. No current forecast, official model decision, group approval, network access or publication. This negative gate result and contrasting train/validation ranking are worth preserving for peer review. The proposed GitHub publication draft is this note plus the new r12 source/tests and permitted hash evidence, under Jimmy's attribution; not datasets by default. Await explicit content/destination consent before any push/PR/Drive change. Next research step is methodological review of these comparisons and timing assumptions; final-test access requires Jimmy's later explicit request.



## Publication authorised, 2 November 2026
Jimmy explicitly requested this completed comparison uploaded to GitHub and shared Drive. Publication is limited to contributor code/tests, this record, aggregate metrics/states and permitted reproducibility metadata. Raw datasets, per-origin price predictions, credentials and machine-specific configurations/logs remain excluded. No final model selection, group approval or merge is requested. The seven stagewise tests passed again at publication; original computation and settings are unchanged. See [package README](stagewise_absolute_huber_r12/README.md) and [aggregate evidence](stagewise_absolute_huber_r12/aggregate_evidence.json). Earlier pending/unpublished statements describe the execution stage before this publication request.
