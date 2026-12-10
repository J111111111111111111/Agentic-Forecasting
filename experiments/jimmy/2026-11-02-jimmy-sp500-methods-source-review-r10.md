# Jimmy: alternative S&P forecasting methods and source review, r10

Author: Jimmy, assisted by local Codex. Date accessed: 2026-11-02. Research shortlist only; no new fitted model, market-data retrieval, forecast or group decision. User explicitly requested sources stored on shared Drive; this permits this source-review publication there, not automatic GitHub publication or implementation.

## Research question and context

Which methods would add useful hypotheses beyond OLS/Ridge, window changes and recency weights for Friday-noon to next-Friday S&P 500 official price-index close? Coursework marking uses single-forecast APE, historical MAPE is a diagnostic across origins. The mark deduction is capped, so MAPE is not exactly the same objective as expected capped marks across all possible errors. Retain average error, capped-score summaries and severe errors as separately labelled diagnostics rather than silently changing an earlier rule.

Consulted local PROJECT_STATE.md and Methods Library guidance, Jimmy's previous model-decision/candidate records, primary publisher/official software documentation and the Agent 1 teammate's published MAPE-drift note/driver. Docs establish mathematical/software capabilities, not forecasting superiority. Separate contributors' findings remain attributed; no results are group-adopted. Existing datasets/validation/test were not opened for this review. No deleted cryptocurrency work is recreated.

## Shortlist and research judgement

### 1. Percentage-error-oriented absolute regression: highest-priority hypothesis

Official [QuantileRegressor documentation](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.QuantileRegressor.html) supports conditional quantiles, regularisation and sample weights. A median fit uses absolute rather than squared loss. Ordinary median regression does not itself minimise MAPE.

Proposed adaptation, derived here for the existing simple-return target: if y = A/B - 1 and forecast F = B(1 + f(x)), with positive baseline B and realised level A, APE = 100*|f(x)-y|/(1+y). Thus weighted absolute regression on matured training returns with weights 1/(1+y) matches empirical percentage-error loss, apart from any added regularisation. These weights use observed training labels only, never future evaluation outcomes. This is percentage-error weighting, not recency weighting. Confirm solver arithmetic and constant/near-collinear feature handling before implementation.

Use the existing momentum factor first to isolate loss choice. Benefit is a testable alignment hypothesis, not a promised error reduction. Risk: noisy conditional-median estimation and selection on already exposed periods. Coursework factor mechanism still needs justification even if loss is better aligned.

### 2. Huber regression: robustness hypothesis

Official [HuberRegressor documentation](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.HuberRegressor.html) combines squared treatment of small residuals with absolute treatment of large ones and includes L2 regularisation. It offers a transparent alternative where a few extreme returns dominate fitting. Test on unchanged factors/origins against Ridge. Reducing training outlier influence does not guarantee smaller future crisis errors; extreme returns may contain important information. Huber is not exact MAPE optimisation.

### 3. Low-order autoregression/ARIMA: temporal-dependence hypothesis

[Statsmodels ARIMA documentation](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html) describes autoregressive/moving-average/differencing models and exogenous regressors. The authors' [FPP3 ARIMA chapter](https://otexts.com/fpp3/arima.html) explains the random-walk connection. Start with a predeclared low-order return AR(1) and a random-walk comparator, rather than a large order search on exposed errors. Financial time-series structure may be weak; extra lags can simply fit noise. If using a daily model, count actual trading sessions to target; our Friday-noon decision normally starts from Thursday's close, not an unfinished Friday close. A direct-horizon design avoids silently equating seven calendar days with five trading sessions. Future exogenous inputs must not be supplied as if already known. Justify the lagged-return factor interpretation against coursework requirements.

### 4. Small gradient-boosted trees: nonlinear hypothesis, lower priority

Official [GradientBoostingRegressor documentation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.GradientBoostingRegressor.html) describes additive trees with squared, absolute, Huber or quantile losses. This could test a nonlinear momentum/volatility relationship using one or two existing factors. Keep depth and tree count tightly fixed initially, score exactly matched chronological origins, and disable default nonchronological early-stopping selection or supply a separately chronological design. Existing weekly sample sizes are small: a flexible tree method has considerable overfitting risk. It is a proposed candidate, not implemented Agent 2 support or evidence that complex models improve index forecasts.

### 5. Horizon-matched drift: useful replication, not a new team proposal

The authors' [FPP3 simple-methods section](https://otexts.com/fpp3/toolbox.html#some-simple-forecasting-methods) explains drift. Its textbook level-increment formulation differs from fitting a constant direct-horizon percentage return; do not conflate them. A constant matured horizon-return forecast is simple to calculate and an informative control for whether momentum adds information beyond estimated drift. A standalone drift comparator does not automatically meet the coursework's factor explanation requirement.

Teammate (Agent 1) already published [MAPE-fitted drift r03](https://github.com/J111111111111111111/Agentic-Forecasting/blob/65d3e69990e96707c38a3c257960ee12ae512265/experiments/teammate_agent1/2026-11-01-teammate-agent1-sp500-mape-drift-r03.md). Inspected its [driver](https://github.com/J111111111111111111/Agentic-Forecasting/blob/65d3e69990e96707c38a3c257960ee12ae512265/src/contributors/teammate_agent1/teammate_agent1_sp500_mape_drift.py): it fits a weighted median of matured returns with weights 1/(1+r), verifies training loss and compares against saved mean-drift forecasts. Code inspection supports the stated formula, not a new execution or independent performance verification. Underlying frozen raw inputs and complete outputs were not retrieved in this review, so reported performance is not used to rank this study against Jimmy's differently sampled runs. It remains exploratory, not a group choice. A follow-up must cite this original author and immutable revision and record any changed method/data.

### 6. Fixed forecast combinations: possible later hypothesis, partially explored already

The authors' [FPP3 combinations section](https://otexts.com/fpp3/practical.html#forecast-combinations) discusses averaging forecasts. Combining genuinely different models may diversify error, but highly correlated mistakes can leave little benefit. Jimmy already tested a fixed halfway adjustment between Ridge and unchanged price; merely renaming that an ensemble is not a new experiment. Consider this only after a different base method adds evidence; avoid optimising weights on the exposed evaluation period.

## Recommended next bounded comparison

First prepare percentage-error-oriented absolute regression and Huber with the same one-factor momentum input, unchanged price and the original Ridge on identical origins. Treat this as exploratory development because the historical final test is already exposed. Use matured labels, fitted preprocessing within each origin, fixed initial settings, errors/exclusions and software checks; do not silently increase feature count or declare a fresh holdout. A separately justified AR(1) would be the next distinct family. Defer boosted trees until the small-sample comparison has a defensible evaluation plan. No implementation or new dataset access is authorised by this literature review alone.

These priorities are Jimmy's research judgement informed by sources, not a conclusion from comparative results. Published descriptions cannot resolve current-history publication/revision uncertainty. Fresh prospective observations or a new clearly described evaluation design are necessary for stronger independent assessment; rearranging examined dates does not recreate independence.

## Source register and access scope

See [structured source register](methods_review_r10/sources.json). It records direct URLs, authors/organisations, retrieval date, exact topics inspected, limitations and whether material is primary documentation or team evidence. Relevant sections/API descriptions were read; no complete textbook, private underlying dataset or unseen paper is described as reviewed. Sources are preserved as links and original scoped notes, not redistributed full copyrighted works. Software documentation versions are as displayed online, not claimed to match installed runtime versions. No executable Methods Library card is approved or altered.

## Delivery and next steps

Source register and this review are uploaded to a dated subfolder of the shared Drive Methods Library under the user's explicit request. GitHub publication, code/model execution and final method choice are outside this request. Next: agree the small candidate comparison and its fixed settings, then implement and test it under a new run record. Why: testing every available algorithm on exposed data would increase apparent winners without demonstrating independent predictive skill.
