# Agentic S&P 500 Forecasting System

A modular, audit-grade multi-agent quantitative forecasting system developed for **UCL IFTE0007** (*MSc Banking and Digital Finance*). The system enforces strict separation of concerns across **data acquisition**, **quantitative research & walk-forward backtesting**, and **frozen-model inference**, with cryptographic (SHA-256) provenance, explicit anti-leakage cutoffs, and offline-reproducible evidence bundles.

> **Coursework & Attribution Note:** Built as a UCL IFTE0007 group coursework project. **Jimmy Tran** designed and implemented **Agent 2** (quantitative research & backtesting engine), **Agent 3** (frozen-model execution operator), the **Methods Library**, and the **S&P 500 empirical research suite** (`src/contributors/jimmy/`, `experiments/jimmy/`). **Agent 1** (financial data acquisition layer) was implemented by a group teammate (anonymized here as `Teammate (Agent 1)` for privacy).

---

## System Architecture

The pipeline separates data ingestion, model discovery, and live execution into three independent Python packages so that no single component can silently alter inputs, leak future outcomes, or self-approve a forecast:

```text
┌─────────────────────────────┐
│  Agent 1: Data Acquisition  │  Yahoo Finance, FRED, optional LSEG Workspace
│  (src/agent1/)              │  → Standardised CSVs, SHA-256 manifests, quality & cutoff checks
└──────────────┬──────────────┘
               │ Immutable frozen training / inference snapshots
               ▼
┌─────────────────────────────┐
│  Agent 2: Quant Research    │  Causal factors (momentum, volatility, yields)
│  (src/agent2/)              │  → Walk-forward backtests, No-Change / OLS / Ridge / LAD / Huber
│  + Research Suite           │  → Frozen model states, tail diagnostics, Methods Library
│  (src/contributors/jimmy/)  │
└──────────────┬──────────────┘
               │ Externally approved, hash-pinned model state
               ▼
┌─────────────────────────────┐
│  Agent 3: Frozen Execution  │  Strict input & state hash verification
│  (src/agent3/)              │  → Point forecast, unchanged-price benchmark, independent arithmetic check
└─────────────────────────────┘
```

### Component Breakdown

- **Agent 1 — Financial Data Research (`src/agent1/`, `tests/agent1/`)**
  - Retrieves daily market series from **Yahoo Finance** (`^GSPC`, `^VIX`), **FRED** (`DGS10` 10-year Treasury yield), and optional **LSEG Workspace** desktop.
  - Enforces explicit cutoff timestamps (`--cutoff`) and FRED real-time vintages (`--vintage`), checks calendar gaps against the `XNYS` exchange calendar, and writes immutable versioned snapshots (`data.csv`, `manifest.json`, `quality.json`).
- **Agent 2 — Quantitative Research & Backtesting (`src/agent2/`, `tests/agent2/`, `methods_library/`)**
  - Authored by **Jimmy Tran**. Owns strictly causal factor construction, chronological expanding/rolling walk-forward evaluation, maturity guards (excluding unmatured targets before each Friday 12:00 UTC origin), and bounded model comparisons (No-Change, OLS, Ridge).
  - Includes a curated 18-reference [Methods Library](methods_library/README.md) separating literature review status from implemented code.
- **Agent 3 — Approved Frozen-Model Operator (`src/agent3/`, `tests/agent3/`)**
  - Authored by **Jimmy Tran**. Consumes an externally approved frozen Agent 2 state plus hash-verified Agent 1 inference inputs to generate an immutable point forecast, benchmark comparison, independent arithmetic verification, and full reproduction bundle. Never retrains or selects models.
- **S&P 500 Empirical Research Suite (`src/contributors/jimmy/`, `experiments/jimmy/`)**
  - Authored by **Jimmy Tran**. Contains 28 documented experiment records (`r01`–`r28`) investigating chronological 60/20/20 splits, factor policies, tail-risk diagnostics, recency-weighted Ridge, robust losses (MAPE-weighted LAD and Huber), minute-proxy vs. daily source effects (`r19`), prospective forecasting schedules, and offline submission evidence packaging (`submission/`).

---

## Key Research Methodology & Results

### Forecasting Protocol
- **Target:** Next-Friday official S&P 500 closing price-index level (1-week horizon from Friday 12:00 UTC decision origin, using the `XNYS` exchange calendar; holiday-shortened targets are explicitly excluded rather than shifted).
- **Anti-Leakage & Partitioning:** Strict chronological splits (60% training / 20% validation / 20% held-out test) with matured-label enforcement and frozen training-end model states reused verbatim across validation and final test stages.
- **Independent Verification:** Forecasts are independently audited using 50-digit `Decimal` arithmetic (`jimmy_sp500_minute_study_audit.py`), verifying state hashes, origin alignment, and exact held-out state reuse.

### Controlled Model Comparison (`r19` Study)

In the controlled `r19` study (711 SPX trading sessions split chronologically into 426 training / 142 validation / 143 final-test sessions, comparing minute-derived vs. daily Yahoo closes across 18 configured model variants):

| Model Family | Training MAPE (Minute / Daily) | Validation MAPE (Minute / Daily) | Final Test MAPE (Minute / Daily) | Final Test Max APE (Minute) |
|---|---:|---:|---:|---:|
| **Unchanged (Random Walk Benchmark)** | 2.0588% / 2.0590% | 1.2778% / 1.2801% | 1.6544% / 1.6486% | 4.2270% |
| **OLS (Expanding)** | 2.1081% / 2.1083% | 1.2477% / 1.2444% | 1.5999% / 1.5946% | 4.2278% |
| **Ridge ($\alpha = 1$)** | 2.1076% / 2.1077% | 1.2481% / 1.2448% | 1.5999% / 1.5946% | 4.2230% |
| **Ridge ($\alpha = 10$)** | 2.1036% / 2.1038% | 1.2509% / 1.2476% | 1.5995% / 1.5942% | 4.1846% |
| **MAPE-Weighted LAD** | 2.1540% / 2.1539% | 1.2612% / 1.2589% | 1.6485% / 1.6361% | 4.6227% |
| **Huber ($\alpha = 1$)** | 2.1123% / 2.1125% | 1.3298% / 1.3265% | 1.6027% / 1.5899% | 4.0720% |
| **Momentum-20 (Frozen)** | 2.0550% / 2.0553% | 1.2956% / 1.2920% | 1.5916% / 1.5814% | 3.6587% |
| **Momentum-5 + Volatility-20 (Frozen)** | **1.8914% / 1.8918%** | **1.1798% / 1.1782%** | **1.4958% / 1.4879%** | **3.7565%** |

**Key Takeaways:**
- **Frozen Momentum-5 + Volatility-20** achieved the lowest average error across all three chronological stages (1.4958% final test MAPE, RMSE 134.43 pts vs. 143.05 pts for unchanged), though it exhibited higher training worst-case APE (13.69% vs. 12.20% unchanged), illustrating the mean-vs-tail trade-off in weekly equity forecasting.
- **Source vs. Target Decomposition:** Switching between minute-derived terminal closes and daily Yahoo closes shifted final-stage Ridge MAPE by only `+0.0017` percentage points (input effect) and `+0.0036` percentage points (target definition), confirming that model specification matters far more than terminal-price proxy differences.
- **Negative Results Preserved:** All unsuccessful ablations (shrinkage, recency weighting, nonsmooth LAD instability, and uncertified data sources) are documented transparently in [`experiments/jimmy/`](experiments/jimmy/).

---

## Repository Structure

```text
config/                  # Dataset registry (Yahoo, FRED, LSEG specifications)
src/
  agent1/                # Agent 1: Data acquisition, validation, cutoffs, freezing
  agent2/                # Agent 2: Causal factors, backtesting, regressors, metrics
  agent3/                # Agent 3: Frozen-model execution & verification operator
  contributors/
    jimmy/               # Jimmy Tran's S&P 500 empirical studies, audits & packaging scripts
    teammate_agent1/     # Anonymized teammate's Agent 1 calendar audit & fixtures
tests/
  agent1/                # Offline unit & schema/cutoff tests for Agent 1
  agent2/                # Offline unit, anti-leakage & S&P 500 study tests for Agent 2
  agent3/                # Offline execution, hash-gate & arithmetic tests for Agent 3
experiments/
  jimmy/                 # Chronological research records (r01–r28) & evidence JSONs
  teammate_agent1/       # Agent 1 acquisition & calendar audit records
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

- [Project Research Index (`PROJECT_STATE.md`)](PROJECT_STATE.md)
- [Agent 2 Package Documentation (`src/agent2/README.md`)](src/agent2/README.md)
- [Agent 3 Package Documentation (`src/agent3/README.md`)](src/agent3/README.md)
- [Methods Library (`methods_library/README.md`)](methods_library/README.md)
- [Controlled Minute vs. Daily S&P 500 Study (`r19`)](experiments/jimmy/2026-11-03-jimmy-sp500-minute-model-study-r19.md)
- [Submission Peer-Review Checklist (`submission/PEER_REVIEW_PROMPT.md`)](submission/PEER_REVIEW_PROMPT.md)
