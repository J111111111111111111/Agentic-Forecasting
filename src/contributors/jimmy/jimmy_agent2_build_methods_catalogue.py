"""Build the explicitly scoped initial library. Never runs during experiments.

Only links, metadata and original notes are stored. No textbook files are downloaded.
Use --verify-dois to query Crossref metadata; requires authorised network access.
"""
import argparse
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone


REFERENCES = [
    ("Hyndman, Rob J.; Athanasopoulos, George", 2021, "Forecasting: Principles and Practice", "3rd", "https://otexts.com/fpp3/", None, "forecasting; benchmarks; regression; walk-forward", "Partially reviewed"),
    ("Shumway, Robert H.; Stoffer, David S.", 2025, "Time Series Analysis and Its Applications: With R Examples", "5th", "https://link.springer.com/book/10.1007/978-3-031-70584-7", "10.1007/978-3-031-70584-7", "ARIMA; state space; Bayesian", "Access required"),
    ("Brockwell, Peter J.; Davis, Richard A.", 2016, "Introduction to Time Series and Forecasting", "3rd", "https://link.springer.com/book/10.1007/978-3-319-29854-2", "10.1007/978-3-319-29854-2", "ARMA; multivariate; stationarity", "Access required"),
    ("Hamilton, James D.", 1994, "Time Series Analysis", None, "https://www.jstor.org/stable/j.ctv14jx6sm", "10.2307/j.ctv14jx6sm", "VAR; unit roots; regimes; Kalman", "Access required"),
    ("Tsay, Ruey S.", 2010, "Analysis of Financial Time Series", "3rd", "https://www.wiley.com/en-gb/analysis-of-financial-time-series-3rd-edition-p-9780470644560", "10.1002/9780470644560", "financial returns; GARCH; nonlinear", "Access required"),
    ("Hyndman, Rob J.; Koehler, Anne B.; Ord, J. Keith; Snyder, Ralph D.", 2008, "Forecasting with Exponential Smoothing: The State Space Approach", None, "https://otext.robjhyndman.com/expsmooth/", "10.1007/978-3-540-71918-2", "ETS; state space; intervals", "Catalogued"),
    ("James, Gareth; Witten, Daniela; Hastie, Trevor; Tibshirani, Robert; Taylor, Jonathan", 2023, "An Introduction to Statistical Learning: With Applications in Python", None, "https://www.statlearning.com/", "10.1007/978-3-031-38747-0", "regression; regularisation; trees; ML", "Catalogued"),
    ("Hastie, Trevor; Tibshirani, Robert; Friedman, Jerome", 2009, "The Elements of Statistical Learning", "2nd", "https://hastie.su.domains/ElemStatLearn/", "10.1007/978-0-387-84858-7", "ridge; lasso; ensembles; PCA", "Catalogued"),
    ("Goodfellow, Ian; Bengio, Yoshua; Courville, Aaron", 2016, "Deep Learning", None, "https://www.deeplearningbook.org/", None, "neural networks; recurrent; regularisation", "Catalogued"),
    ("Lopez de Prado, Marcos", 2018, "Advances in Financial Machine Learning", None, "https://www.wiley.com/en-it/advances-in-financial-machine-learning-p-9781119482109", "10.1002/9781119482086", "purging; embargo; financial ML", "Access required"),
    ("Lopez de Prado, Marcos", 2020, "Machine Learning for Asset Managers", None, "https://doi.org/10.1017/9781108883658", "10.1017/9781108883658", "portfolio ML; selection bias", "Access required"),
    ("Breiman, Leo", 2001, "Random Forests", None, "https://doi.org/10.1023/A:1010933404324", "10.1023/A:1010933404324", "random forests; ensemble", "Catalogued"),
    ("Chen, Tianqi; Guestrin, Carlos", 2016, "XGBoost: A Scalable Tree Boosting System", None, "https://doi.org/10.1145/2939672.2939785", "10.1145/2939672.2939785", "boosting; regularisation; nonlinear", "Partially reviewed"),
    ("Bergmeir, Christoph; Hyndman, Rob J.; Koo, Bonsoo", 2018, "A Note on the Validity of Cross-validation for Evaluating Autoregressive Time Series Prediction", None, "https://robjhyndman.com/publications/cv-time-series/", "10.1016/j.csda.2017.11.003", "CV; autoregression; conditional validity", "Partially reviewed"),
    ("Bailey, David H.; Borwein, Jonathan M.; Lopez de Prado, Marcos; Zhu, Qiji Jim", 2017, "The Probability of Backtest Overfitting", None, "https://escholarship.org/uc/item/4w1110bb", "10.21314/JCF.2016.322", "multiple trials; overfitting; CSCV", "Partially reviewed"),
    ("White, Halbert", 2000, "A Reality Check for Data Snooping", None, "https://doi.org/10.1111/1468-0262.00152", "10.1111/1468-0262.00152", "multiple testing; data snooping", "Access required"),
    ("Diebold, Francis X.; Mariano, Roberto S.", 1995, "Comparing Predictive Accuracy", None, "https://doi.org/10.1080/07350015.1995.10524599", "10.1080/07350015.1995.10524599", "paired forecast tests; dependent losses", "Access required"),
    ("Hyndman, Rob J.; Koehler, Anne B.", 2006, "Another Look at Measures of Forecast Accuracy", None, "https://doi.org/10.1016/j.ijforecast.2006.03.001", "10.1016/j.ijforecast.2006.03.001", "MAPE; MASE; accuracy", "Partially reviewed"),
]

TOPICS = {
    "traditional": ["No-change and random walk", "Drift and historical mean", "Moving averages and exponential smoothing", "Linear and multiple regression", "Autoregressive and distributed-lag", "ARIMA ARIMAX SARIMAX", "VAR", "GARCH and volatility", "State-space and Kalman", "Regime switching", "Bayesian forecasting"],
    "machine_learning": ["Ridge Lasso Elastic Net", "Feature selection and dimensionality reduction", "PCA and latent factors", "Decision trees", "Random forests", "Gradient boosting and XGBoost", "Support vector regression", "Neural-network regression", "RNN and LSTM", "Deep time-series forecasting", "Ensemble forecasting", "Interpretability and feature importance", "Hyperparameter optimisation and regularisation"],
    "validation": ["Chronological holdout", "Expanding-window backtesting", "Rolling-window backtesting", "Walk-forward retraining", "Nested time-series validation", "Purged and embargoed splits", "Overlapping labels", "Point-in-time feature availability", "Data revisions and vintages", "Survivorship and selection bias", "Multiple hypothesis testing", "Backtest overfitting", "Structural breaks", "Forecast accuracy metrics", "Model stability", "Sensitivity analysis", "Prediction intervals and scenarios"],
}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build(root, verify=False):
    root = Path(root)
    if (root / "catalogue.json").exists():
        raise ValueError("Existing library refused; updates need a versioned pending-review proposal")
    sources = []
    for i, (authors, year, title, edition, url, doi, topics, status) in enumerate(REFERENCES, 1):
        entry = {"id": f"REF-{i:03d}", "authors": authors, "year": year, "title": title,
                 "edition": edition, "url": url, "doi": doi, "topics": topics.split("; "),
                 "access_status": status, "checked_on": "2026-10-26", "reviewer": "Codex assisting Jimmy",
                 "human_review": "pending", "version": 1,
                 "access_note": "Metadata/landing page only; substantive chapters not inspected",
                 "metadata_verification": "Author/publisher page inspected in build session; see sources/access_log.md"}
        if status == "Access required":
            entry["access_note"] = "Relevant full text not accessed; use authorised UCL Library/publisher access"
        if i == 1:
            entry["reviewed_sections"] = ["Online chapter 5: sections 5.2, 5.8, 5.10", "Online chapter 7: sections 7.1-7.3, 7.6, 7.9"]
            entry["access_note"] = "Only designated online sections reviewed; not the entire book; online text updates"
        if i in (13, 14, 15, 18):
            entry["reviewed_sections"] = ["Author/repository abstract only; full methodological arguments not reviewed"]
        if verify and doi:
            import requests
            try:
                response = requests.get("https://api.crossref.org/works/" + doi, timeout=25)
                response.raise_for_status()
                record = response.json()["message"]
                entry["crossref"] = {k: record.get(k) for k in ("DOI", "title", "author", "published", "publisher", "container-title", "volume", "issue", "page")}
                entry["metadata_verification"] = "Crossref DOI registration checked; compare edition/year with author/publisher entry"
            except Exception as exc:
                entry["metadata_verification_error"] = type(exc).__name__
        sources.append(entry)
    write(root / "catalogue.json", {"version": "1.0.0", "author": "Jimmy", "scope": "Initial catalogue; not group-approved", "references": sources})
    write(root / "topics.json", {"families": TOPICS, "note": "Discovery catalogue only. A topic is not executable support or a reviewed method card."})
    cards = [
        ("M001", "No-change price-index benchmark", "forecasting", "P_hat(target)=P(last available close)", ["REF-001"], "Online chapter 5, 5.2 naive method", "No fitted parameters", "no_change", "No predictable conditional price change over the selected horizon", "Low bias/variance reference; can miss drift or regimes"),
        ("M002", "OLS return regression", "forecasting", "r(target)=beta0+X(origin) beta+error; P_hat=P_base*(1+r_hat)", ["REF-001"], "Online chapter 7, 7.1-7.3 and 7.9", "Minimise sum squared return errors; SVD least squares", "ols", "Conditional mean is approximately linear; parameters stable enough locally", "Spurious levels regressions avoided by modelling returns; residual dependence still matters"),
        ("M003", "Ridge return regression", "machine_learning", "argmin_beta sum((y-b0-Z beta)^2)+alpha*sum(beta^2)", ["REF-007", "REF-008"], "scikit-learn Ridge API objective and common pitfalls (implementation reference; textbook sections not reviewed)", "Training-only standardisation; unpenalised intercept; fixed alpha", "ridge", "Shrinkage may reduce variance with correlated/noisy predictors", "Bias increases; alpha selection requires nested chronological training evaluation"),
        ("V001", "Expanding / rolling walk-forward evaluation", "backtesting", "Train(origin)={i: origin_i<origin AND label_available_i<=origin}; rolling takes last W eligible origins", ["REF-001"], "Online chapter 5, 5.10 time series cross-validation", "Refit at explicit frequency on matured labels only", "backtest", "Historical task resembles intended deployment; past regimes may differ", "Repeated model comparisons still cause selection bias; overlapping horizons induce dependence"),
        ("V002", "Point-in-time inputs and matured labels", "backtesting", "feature_available<=origin; label_available<=fit_origin; event_close<=available", ["REF-001"], "Online chapter 7, 7.6 ex-ante versus ex-post; application-specific timestamp rules are project design", "Check every timestamp; reject unknowns in strict mode", "data_checks", "Availability and revision evidence are accurate and complete", "Assumed publication lag cannot prove historical availability or absence of revisions"),
        ("V003", "Paired point-forecast accuracy", "backtesting", "MAPE=100*mean(abs(pred-actual)/actual); MAE=mean(abs(error)); RMSE=sqrt(mean(error^2))", ["REF-001", "REF-018"], "Online chapter 5, 5.8 point forecast accuracy; REF-018 abstract only", "Common forecast origins and identical target definitions", "metrics", "Positive actual price levels; specified loss is relevant", "MAPE fails at zero and is unsuitable for near-zero returns; no significance inferred"),
    ]
    for mid, name, family, formula, refs, section, fit, implementation, assumption, limitation in cards:
        card = {"id": mid, "name": name, "family": family, "version": "1.0.0", "updated": "2026-10-26",
                "problems": "Transparent short-horizon price-index forecast research and independent comparison",
                "mathematical_specification": formula, "assumptions": [assumption],
                "data_types": "Positive daily price levels; optional explicitly timestamped economic factors",
                "horizons": "Configured forecast origins and target dates; no universal optimum",
                "useful_when": "A bounded, interpretable comparison is required", "failure_conditions": [limitation],
                "required_data": "Fixed Agent 1 training-only CSV and manifest, hashes, units, calendar and availability policy",
                "estimation": fit, "hyperparameters": "ridge alpha; rolling window; factor lookback; retrain frequency, fixed before evaluation",
                "validation": "Chronological expanding/rolling origins; benchmark; planned sensitivity; no protected data",
                "leakage_risks": ["Unmatured outcomes", "Future preprocessing", "Friday close before noon cutoff", "Revised macro history"],
                "compute": "Small CPU/NumPy calculation; no GPU or AI account", "interpretability": "Explicit factor units, coefficients and paired errors",
                "references": refs, "verified_sections": section,
                "implementation_reference": "https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html" if mid == "M003" else None,
                "implementation": {"status": "implemented_pending_tests", "entry": implementation},
                "review": {"status": "initial_source_grounded", "prepared_by": "Jimmy with Codex", "human_reviewer": None,
                           "group_approved": False, "note": "Initial scoped implementation guidance; publication is not scientific endorsement"},
                "history": [{"version": "1.0.0", "change": "Initial source-grounded card; unreviewed books explicitly distinguished"}]}
        write(root / "cards" / f"{mid}.json", card)
    (root / "pending_review").mkdir(parents=True, exist_ok=True)
    (root / "approvals").mkdir(parents=True, exist_ok=True)
    write(root / "initial_versions.json", {p.stem: hashlib.sha256(p.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
                                           for p in sorted((root / "cards").glob("*.json"))})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", default="methods_library")
    p.add_argument("--verify-dois", action="store_true")
    args = p.parse_args()
    build(args.root, args.verify_dois)
