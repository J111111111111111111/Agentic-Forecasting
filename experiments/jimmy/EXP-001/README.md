# EXP-001 - five-session S&P 500 momentum

Author: Jimmy. Status: **proposed; blocked on authorised training-only inputs**. No empirical result is claimed.

Question: does a five-session price-index momentum factor improve next-Friday closing-level forecasts relative to no-change at Friday noon UTC origins?

Bounded design: no-change, OLS return regression and Ridge return regression (alpha=1); one factor; expanding-window default and a separately named rolling-window sensitivity run. Target is the next Friday official S&P 500 price-index close, not an ETF or total-return index. Calendar holidays must be excluded with reasons. Choose a sufficiently long initial training window before running; do not select it by evaluation performance.

The package has a real end-to-end synthetic demonstration (`python -m src.agent2.cli demo --output .tmp/agent2-demo-r01`). It is not EXP-001, real market data or empirical evidence. The separate Desktop Model 2 downloads were requested for storage only and are not used here.

## Required next action

Review `agent1_data_request.json`, confirm the authorised training date bounds, and supply a separate Agent 1 CSV/manifest containing only that range. Broad shared snapshots containing validation/test dates remain closed. Fix paths and checksums in `experiment.template.json`; confirm availability evidence or explicitly authorise an exploratory assumption. Set access authorisation true only after that review. Supply actual historical origins/evaluation boundaries and a unique run ID such as EXP-001-r01.

The template intentionally cannot run as supplied. Once prepared:

```powershell
python -m src.agent2.cli experiment inspect experiments/jimmy/EXP-001/experiment.json
python -m src.agent2.cli experiment run --config experiments/jimmy/EXP-001/experiment.json
```

Record comparable results, failures, exact inputs/code and unresolved timing/revision issues in a new dated Jimmy experiment note. No official model promotion or group adoption follows automatically.
