# Massive 2023-present source selection: access and timing check

Author: Jimmy, assisted by local Codex. Date: 1 November 2026. Local discovery/blocked acquisition record. No downloaded sample, model, group approval or publication.

Jimmy selected the previously discussed Massive index history from 2023 to the latest completed day. Proposed exact scope: S&P 500 price index `I:SPX`, 2023-02-14 through 2026-10-30. This is a separate source audit; it does not authorise treating original final-test dates as fresh training, evaluating the protected test, or accepting unknown timing as verified. The [earlier source screening](2026-11-01-jimmy-sp500-publication-source-search-r01.md) remains historical context.

## Correction to initial access guidance

The [daily aggregate endpoint documentation](https://massive.com/docs/rest/indices/aggregates/custom-bars) lists the endpoint under all Indices plans and history from 2023-02-14. That general endpoint access does **not** establish instrument-specific access. The [official Indices FAQ](https://massive.com/indices) explicitly excludes SPX, DJI, RUT and VIX from Basic and requires a paid Indices tier. Initial assistant commentary incorrectly suggested a free account would suffice for S&P 500; corrected as soon as the instrument restriction was discovered, including when Jimmy responded that he would create a free account. No upgrade or purchase was requested or executed. A free API key may be obtained but does not resolve this entitlement.

Checked only presence (not values) of MASSIVE_API_KEY and POLYGON_API_KEY in the Windows user environment: both absent at the time of checking. Jimmy then indicated intent to create a free account and save a key; this is not evidence that a key has been saved or a paid entitlement exists. No data request, authentication attempt or raw response is claimed. No adapter was added: the discovered access blocker makes implementation premature, and the current Agent 1 providers cannot retrieve Massive.

## Technical and methodological contract

Inspected Agent 1 provider registration, service request/result types, existing tests, root/component instructions, current git status and branch. Keep any future provider under src/agent1/providers with bounded requests, credential-safe errors, explicit registration and tests. Do not silently alter existing providers or treat Yahoo/FRED snapshots as Massive data.

Proposed endpoint: `/v2/aggs/ticker/I:SPX/range/1/day/2023-02-14/2026-10-30` on the official Massive API. [Authentication documentation](https://massive.com/docs/rest/quickstart) supports bearer headers; never put credentials into tracked commands, raw logs or URLs. [Instrument source documentation](https://massive.com/knowledge-base/article/where-does-massive-source-their-indices-data) identifies I:SPX as the S&P 500; verify live reference metadata before accepting returned bars. Daily OHLC records describe aggregate-window start timestamps, not original publication times. Preserve this distinction and leave availability unknown without independent evidence.

The [tick-level flat-file page](https://massive.com/docs/flat-files/indices/values) is a separate paid-access route. Its [availability documentation](https://massive.com/docs/flat-files/indices/overview) says approximately 11 a.m. Eastern next day; this cannot silently become Thursday close availability at Friday noon UTC. Do not apply a flat-file delivery schedule as verified per-record timing for REST data, or infer a revision archive from event timestamps.

An entitled sample still needs schema, time-zone, original/corrected-value and availability evidence before it qualifies under Jimmy's exclusion rule. New date coverage alone does not repair historical point-in-time validity. If source admission later succeeds, predeclare a new evaluation protocol accounting for overlap with the original held-out dates and document any loss of test independence before numeric evaluation. No re-split is authorised or performed by this access check.

Status: acquisition blocked by missing key/confirmed SPX entitlement; strict historical eligibility additionally unresolved. No code changes, synthetic test run, live acquisition, account creation, payment or shared update occurred. Existing validation/test files remained closed. Next action is source/access clarification before adapter work or subscription; do not encourage purchase before confirming the required timing/revision evidence.
