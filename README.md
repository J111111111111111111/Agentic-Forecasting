# Agentic S&P 500 Forecasting System

This Python project forecasts the next Friday’s S&P 500 close. Three agents collect and validate market data, evaluate forecasting models with walk-forward backtests, and generate forecasts from a frozen model. The repository includes the data snapshots and verification scripts needed to reproduce the results offline.

> Developed solely by **Jimmy Tran** as coursework for UCL (MSc Banking and Digital Finance).

## How accurate were the forecasts?

In the final test period of the `r19` study, the momentum-and-volatility model’s forecasts were off by **about 1.50% on average**. A simple baseline that predicted the index would stay at its latest observed level was off by **about 1.65%**. Both figures use minute-derived closing prices and measure the average size of the percentage error.

[See the full model comparison](#controlled-model-comparison-r19-study)

---

## Tech Stack & Quantitative Methods

- **Languages & Libraries:** Python 3.12, `pandas`, `NumPy`, `exchange-calendars`, `pytest`
- **Models:** Random-Walk Benchmark, OLS, Ridge Regression (α = 1, 10), Recency-Weighted Ridge, MAPE-Weighted LAD, Huber Regression
- **Features:** Causal 5-day & 20-day momentum, 20-day realised log-return volatility, 10-year US Treasury yield levels & changes
- **Data & Verification:** Yahoo Finance (`^GSPC`, `^VIX`), FRED (`DGS10`), optional LSEG Workspace API, SHA-256 snapshot manifests, 50-digit `Decimal` independent arithmetic audits

---

## System Architecture

The pipeline separates data ingestion, model discovery, and live execution into three independent Python packages so that no single component can silently alter inputs, leak future outcomes, or self-approve a forecast:

```mermaid
flowchart LR
    A["<b>Agent 1: Data Acquisition</b><br/><i>src/agent1/</i><br/>Yahoo Finance · FRED · LSEG<br/>Cutoff &amp; vintage checks<br/>SHA-256 frozen snapshots"]
    B["<b>Agent 2: Quant Research</b><br/><i>src/agent2/ &amp; src/contributors/jimmy/</i><br/>Causal factors &amp; walk-forward backtests<br/>OLS · Ridge · LAD · Huber<br/>Frozen states &amp; tail diagnostics"]
    C["<b>Agent 3: Frozen Execution</b><br/><i>src/agent3/</i><br/>Hash-pinned state &amp; input checks<br/>Point forecast &amp; benchmark<br/>Independent arithmetic audit"]

    A -- "Immutable training &amp; inference CSVs + manifests" --> B
    B -- "Externally approved frozen model state" --> C
    A -. "Verified inference snapshot" .-> C
```

### Component Breakdown

- **Agent 1 — Financial Data Research (`src/agent1/`, `tests/agent1/`)**
  - Retrieves daily market series from **Yahoo Finance** (`^GSPC`, `^VIX`), **FRED** (`DGS10` 10-year Treasury yield), and optional **LSEG Workspace** desktop.
  - Enforces explicit cutoff timestamps (`--cutoff`) and FRED real-time vintages (`--vintage`), checks calendar gaps against the `XNYS` exchange calendar, and writes immutable versioned snapshots (`data.csv`, `manifest.json`, `quality.json`).
- **Agent 2 — Quantitative Research & Backtesting (`src/agent2/`, `tests/agent2/`, `methods_library/`)**
  - Owns strictly causal factor construction, chronological expanding/rolling walk-forward evaluation, maturity guards (excluding unmatured targets before each Friday 12:00 UTC origin), and bounded model comparisons (No-Change, OLS, Ridge).
  - Includes a curated 18-reference [Methods Library](methods_library/README.md) separating literature review status from implemented code.
- **Agent 3 — Approved Frozen-Model Operator (`src/agent3/`, `tests/agent3/`)**
  - Consumes an externally approved frozen Agent 2 state plus hash-verified Agent 1 inference inputs to generate an immutable point forecast, benchmark comparison, independent arithmetic verification, and full reproduction bundle. Never retrains or selects models.
- **S&P 500 Empirical Research Suite (`src/contributors/jimmy/`, `experiments/jimmy/`)**
  - Contains 28 documented experiment records (`r01`–`r28`) investigating chronological 60/20/20 splits, factor policies, tail-risk diagnostics, recency-weighted Ridge, robust losses (MAPE-weighted LAD and Huber), minute-proxy vs. daily source effects (`r19`), prospective forecasting schedules, and offline submission evidence packaging (`submission/`).

---

## Key Research Methodology & Results

### Forecasting Protocol
- **Target:** Next-Friday official S&P 500 closing price-index level (1-week horizon from Friday 12:00 UTC decision origin, using the `XNYS` exchange calendar; holiday-shortened targets are explicitly excluded rather than shifted).
- **Anti-Leakage & Partitioning:** Strict chronological splits (60% training / 20% validation / 20% held-out test) with matured-label enforcement and frozen training-end model states reused verbatim across validation and final test stages.
- **Independent Verification:** Forecasts are independently audited using 50-digit `Decimal` arithmetic (`jimmy_sp500_minute_study_audit.py`), verifying state hashes, origin alignment, and exact held-out state reuse.

### Controlled Model Comparison (`r19` Study)

In the controlled `r19` study (711 SPX trading sessions split chronologically into 426 training / 142 validation / 143 final-test sessions, comparing minute-derived vs. daily Yahoo closes across 18 configured model variants):

![S&P 500 1-Week Forecasting — Final Held-Out Test MAPE Comparison](docs/r19_model_comparison.svg)

| Model Family | Training MAPE (Minute / Daily) | Validation MAPE (Minute / Daily) | Final Test MAPE (Minute / Daily) | Final Test Max APE (Minute) |
|---|---:|---:|---:|---:|
| **Unchanged (Random Walk Benchmark)** | 2.0588% / 2.0590% | 1.2778% / 1.2801% | 1.6544% / 1.6486% | 4.2270% |
| **OLS (Expanding)** | 2.1081% / 2.1083% | 1.2477% / 1.2444% | 1.5999% / 1.5946% | 4.2278% |
| **Ridge (α = 1)** | 2.1076% / 2.1077% | 1.2481% / 1.2448% | 1.5999% / 1.5946% | 4.2230% |
| **Ridge (α = 10)** | 2.1036% / 2.1038% | 1.2509% / 1.2476% | 1.5995% / 1.5942% | 4.1846% |
| **MAPE-Weighted LAD** | 2.1540% / 2.1539% | 1.2612% / 1.2589% | 1.6485% / 1.6361% | 4.6227% |
| **Huber (α = 1)** | 2.1123% / 2.1125% | 1.3298% / 1.3265% | 1.6027% / 1.5899% | 4.0720% |
| **Momentum-20 (Frozen)** | 2.0550% / 2.0553% | 1.2956% / 1.2920% | 1.5916% / 1.5814% | 3.6587% |
| **Momentum-5 + Volatility-20 (Frozen)** | **1.8914% / 1.8918%** | **1.1798% / 1.1782%** | **1.4958% / 1.4879%** | **3.7565%** |

**Key Takeaways:**
- **Frozen Momentum-5 + Volatility-20** achieved the lowest average error across all three chronological stages (1.4958% final test MAPE, RMSE 134.43 pts vs. 143.05 pts for unchanged), though it exhibited higher training worst-case APE (13.69% vs. 12.20% unchanged), illustrating the mean-vs-tail trade-off in weekly equity forecasting.
- **Source vs. Target Decomposition:** Switching between minute-derived terminal closes and daily Yahoo closes shifted final-stage Ridge MAPE by only `+0.0017` percentage points (input effect) and `+0.0036` percentage points (target definition), confirming that model specification matters far more than terminal-price proxy differences.
- **Negative Results Preserved:** All unsuccessful ablations (shrinkage, recency weighting, nonsmooth LAD instability, and uncertified data sources) are documented transparently in [`experiments/jimmy/`](experiments/jimmy/).

---

## Key Repository Paths

```text
config/                  # Dataset registry (Yahoo, FRED, LSEG specifications)
src/
  agent1/                # Agent 1: Data acquisition, validation, cutoffs, freezing
  agent2/                # Agent 2: Causal factors, backtesting, regressors, metrics
  agent3/                # Agent 3: Frozen-model execution & verification operator
  contributors/
    jimmy/               # Jimmy Tran's S&P 500 empirical studies, audits & packaging scripts
tests/
  agent1/                # Offline unit & schema/cutoff tests for Agent 1
  agent2/                # Offline unit, anti-leakage & S&P 500 study tests for Agent 2
  agent3/                # Offline execution, hash-gate & arithmetic tests for Agent 3
experiments/
  jimmy/                 # Chronological research records (r01–r28) & evidence JSONs
methods_library/         # Curated 18-reference quantitative methods catalogue
shared_data/             # Frozen shared market snapshots & manifests
submission/              # Peer-review prompt, release manifest & submission docs
```

---

## Quick Start & Offline Reproduction

Requires **Python 3.11+** (tested on Python 3.12). All unit and verification tests run completely offline without API keys or network access.

```powershell
git clone https://github.com/J111111111111111111/Agentic-Forecasting.git
cd Agentic-Forecasting
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m pytest -q
```

On macOS/Linux, activate with `source .venv/bin/activate`.

### CLI Entry Points

```powershell
# Agent 1 — List & inspect registered datasets (FRED_API_KEY optional for live fetches)
python -m src.agent1.cli list
python -m src.agent1.cli fetch sp500_price --start 2016-01-01 --end 2026-10-20
python -m src.agent1.cli validate sp500_price

# Agent 2 — Quantitative research & backtesting
python -m src.agent2.cli --help

# Agent 3 — Approved frozen-model execution
python -m src.agent3.cli --help

# Bounded S&P 500 training-only research wrapper
python -m src.contributors.jimmy.jimmy_sp500_bounded_research --help
```

For exact environment reproducibility, `requirements-lock.txt` and `requirements-agent2-lock.txt` pin the tested Windows Python 3.12 package versions.

---

## Further Documentation

- [Experiments Index (`experiments/jimmy/README.md`)](experiments/jimmy/README.md) — Guided map of all 28 research runs
- [Project Research Index (`PROJECT_STATE.md`)](PROJECT_STATE.md)
- [Agent 2 Package Documentation (`src/agent2/README.md`)](src/agent2/README.md)
- [Agent 3 Package Documentation (`src/agent3/README.md`)](src/agent3/README.md)
- [Methods Library (`methods_library/README.md`)](methods_library/README.md)
- [Controlled Minute vs. Daily S&P 500 Study (`r19`)](experiments/jimmy/2026-11-03-jimmy-sp500-minute-model-study-r19.md)
- [Submission Peer-Review Checklist (`submission/PEER_REVIEW_PROMPT.md`)](submission/PEER_REVIEW_PROMPT.md)
