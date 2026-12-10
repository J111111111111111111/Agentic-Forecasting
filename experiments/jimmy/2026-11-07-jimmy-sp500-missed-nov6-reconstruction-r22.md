# Missed 6 November reconstruction — r22

Jimmy requested reconstruction of yesterday's forecasts. Actual execution started7November2026 17:12:49.894654UTC, with historical information cutoff6November2026 22:15UTC. Reused the unchanged [r21 reconstruction implementation and checks](2026-11-06-jimmy-sp500-missed-nov5-reconstruction-r21.md). Root/project instructions and source code/configuration were inspected. No saved6November prospective issuance was found. Results retain retrospective status.

Agent1 CLI acquired Yahoo ^GSPC daily index-point history for2010-01-01 through2026-11-06. First acquisition failed, one network-permitted retry succeeded. Receipt7November17:11:21.422688UTC. Source CSV SHA-25687321877b324af298cad26939899bb42469437879376e22b6208050c32cf530e; manifest13e23c9591a9697983ca10dff8f07127fdea60c5f781d35fbca6bd8fbfd9b87b. Original acquisition component belongs to Teammate (Agent 1), forecasting research to Jimmy.

Source hashes/quality, frozen setup hashes and scheduled-code hash matched. Source ended exactly6November, with no later observations entering calculations. Fixed model settings were refitted only on labels matured by the historical cutoff. All12 predictions passed50-digit independent Decimal checks to1e-8 points. No source/model code changes or new unit-test execution occurred in this rerun. The r21 synthetic checks remain the implementation's test evidence.

Baseline6November close7376.85986328125. Targets9November and13November at21UTC, without holiday shifts.

| Model | Reconstructed9Nov | Reconstructed13Nov |
|---|---:|---:|
| Unchanged | 7376.85986328125 | 7376.85986328125 |
| Ridge | 7386.969519191895 | 7410.414650248951 |
| MAPE absolute | 7385.965072777403 | 7415.890925521148 |
| Huber | 7389.505574872484 | 7422.7486075245915 |
| Recency91 | 7382.47502537703 | 7409.418952150767 |
| Recency182 | 7385.149861801952 | 7414.964550028725 |

Also scored the r21 reconstructed estimates targeting6November, preserving their retrospective designation. APEs were unchanged0.313546%, Ridge0.115732%, LAD0.153185%, Huber0.083490%, RW910.205392%, RW1820.150933%. Original predictions/creation times are preserved. These results are separate from genuine prospective scoring.

Evidence is stored in data/research/jimmy/2026-11-07-sp500-missed-20261106-r22/, with acquisition attempts, reconstruction.json, fit states/audit, hashes, retrospective_prior_outcomes.json and verified shared-log receipt. The authorised model log received12 reconstructed rows and6 retrospective outcomes using revision guards, unique IDs and readback. No raw data or code was externally published. Existing models, schedules, source snapshots and protected partition files were preserved.

Current-history prices were retrieved after the intended run and may contain revisions. Close-plus-one-hour availability is an assumption. Retrospective reconstruction cannot recover original issuance or prove historical availability. No group model decision or coursework forecast is implied. Next: observe9/13November closes, retaining retrospective labels when calculating errors.

Reproduce using the saved acquisition and a new destination:

```powershell
python -W ignore::DeprecationWarning -m src.contributors.jimmy.jimmy_sp500_reconstruct_missed_run --artifact data/research/jimmy/2026-11-07-sp500-missed-20261106-r22/acquisition-attempt2/data/processed/sp500_price/20261107T171121_106994398ee5 --cutoff 2026-11-06T22:15:00Z --output NEW_LOCAL_OUTPUT
```
