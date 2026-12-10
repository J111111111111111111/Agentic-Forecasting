# Shared acquisition test — 25 October 2026

Additional source material: [Jimmy's user-supplied minute index archive, added 3 November 2026](2026-11-03-jimmy-user-supplied-minute-indices/README.md). It is separate from the acquisition snapshots below; provider, timezone and historical availability are unverified, and it is not an approved model input.

These are the two snapshots explicitly requested for sharing by the repository owner. Other downloaded data, diagnostics and credentials remain excluded from Git. No LSEG data is included. This folder does not grant additional rights to redistribute provider data.

| Dataset | Source | Numeric observations | Coverage of numeric observations | Units |
|---|---|---:|---|---|
| S&P 500 price index | Yahoo Finance `^GSPC` | 4,228 | 2010-01-04 to 2026-10-23 | index points |
| US 10-year Treasury yield | FRED `DGS10` | 4,204 | 2010-01-04 to 2026-10-22 | percent |

Both requests used the inclusive range 2010-01-01 through 2026-10-25. Each subfolder under `2026-10-25/` contains `data.csv`, `quality.json`, `manifest.json` and `source.raw`. The manifest's raw path is relative to its folder; original data and raw bytes are unchanged and SHA-256 hashes can be checked. The Git attributes preserve CSV/raw bytes across platforms.

S&P 500 data has no missing values or unexpected exchange-session gaps in the report. Treasury data has 4,385 rows including 181 missing values, kept as empty CSV cells. The FRED response has no 2026-10-23 row. Four daily relative changes exceed the review threshold. Source-specific nonpublication days have not all been independently classified. Nothing was filled or interpolated.

These are current-history research snapshots, not verified point-in-time inputs. Publication timestamps remain unknown. Yahoo is unofficial; FRED history can include revisions. Read quality reports before downstream use. This acquisition test selects no forecasting model or market for the team.

## Use the data without API credentials

From the repository root, after installing dependencies:

```python
import hashlib
import json
from pathlib import Path
import pandas as pd

folder = Path('shared_data/2026-10-25/sp500_price')
manifest = json.loads((folder / 'manifest.json').read_text())
assert hashlib.sha256((folder / 'data.csv').read_bytes()).hexdigest() == manifest['csv_sha256']
prices = pd.read_csv(folder / 'data.csv', float_precision='round_trip')
yields = pd.read_csv('shared_data/2026-10-25/us_10y_yield/data.csv', float_precision='round_trip')
```

`value` is the S&P 500 Close or the Treasury yield in percent. The price CSV also retains available OHLC/volume fields. Do not silently forward-fill or assume that equal observation dates imply equal availability times.

Fresh downloads use `python -m src.agent1.cli fetch ...` and are stored separately under ignored `data/`; they do not change these shared snapshots. The shared snapshot does not populate `Storage.latest()` on a clean clone; read its explicit CSV path as above, or fetch a new local dataset first.
