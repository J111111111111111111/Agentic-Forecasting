# S&P 500 historical publication evidence: online source discovery

Author: Jimmy, assisted by local Codex. Date: 1 November 2026. Local source-discovery record; candidates, not validated datasets or a group decision.

Question: can a source supply original S&P 500 price-index values with credible historical availability and correction evidence, rather than only observation dates? This follows [Agent 1's FRED/Yahoo API audit](2026-11-01-jimmy-sp500-source-audit-r01.md) and the [timing exclusion review](2026-11-01-jimmy-sp500-timing-methodology-r01.md). Earlier empirical results remain excluded from selection. Original Agent 1 acquisition author: Teammate (Agent 1); this investigation: Jimmy.

Consulted existing repository/project guidance, source-audit records and Agent 1 provider capabilities in the current research context. Actual `python -m src.agent1.cli list` executed successfully and confirmed registered acquisition components. Agent 1 is a deterministic acquisition component, not an autonomous web-search service: Codex performed the online documentation research around its acquisition contract. No historical sample from the new candidate providers was downloaded. The existing Agent 1 Yahoo/FRED/LSEG desktop adapters have no Tick History, S&P Data Services, Nasdaq Data Link or Massive adapter. No API entitlement, provider purchase, model, private account or dataset access is inferred from a documentation page.

## Candidates and evidence inspected

### LSEG Tick History: priority candidate for access verification

The [official product page](https://www.lseg.com/en/data-analytics/market-data/data-feeds/tick-history) describes instrument/field/date-specific historical extracts and archive coverage back to 1996. The [REST API catalog](https://developers.lseg.com/en/api-catalog/refinitiv-tick-history/refinitiv-tick-history-rth-rest-api) provides a separate acquisition route. The legacy [2017 use-case reference, chapter 17](https://developers.lseg.com/content/dam/devportal/articles/how-expand-chain-ric-using-tick-history-rest-api-python/Thomson%20Reuters%20Tick%20History%2011.0%20REST%20API%20Use%20Cases%20Reference%20v1.0.pdf) documents timestamped correction messages and original-value identifiers for an equity example. This is evidence of relevant product functionality, not proof that .SPX index messages have the same fields or current API schema.

Need to verify: .SPX instrument entitlement and 2010 coverage; original disseminated index levels versus corrected history; timestamp timezone/semantics and historical clock quality; index final-close identification; correction/restatement handling; preservation of original messages; sample export hashes and distribution evidence. A source event timestamp, archive-release time, client-receipt time and current download time are different clocks. Select the availability clock relevant to the declared historical information channel. Existing Workspace desktop .SPX denial does not establish either access to or denial from the separate Tick History product. No Tick History session or extraction was attempted without confirmed credentials/entitlement. The university may have access, but this was not checked or assumed.

### S&P DJI Data Services / SPICE: primary-source candidate

The [official API overview](https://www.spglobal.com/spdji/en/landing/topic/api-data-solutions/) documents historical end-of-day index data, notification services, reference/history discovery and an authenticated Data Services account. It does not establish public access to a complete archive of original publication timestamps and all restatements. Ask whether original and corrected S&P 500 price-index files, first-distribution timestamps and revision lineage are retained historically, including 2010 onward. A current historical file can be corrected retrospectively and is insufficient by itself. No subscriber account was accessed and no provider contacted. Scope inspected: overview page, not the subscriber API schema or sample archive.

### Massive historical index-value files: timestamped but incompatible with the present study without redesign

[Index overview](https://massive.com/docs/flat-files/indices/overview) describes historical values, UTC timestamps and approximate next-day file availability at 11 a.m. Eastern. [Values product](https://massive.com/docs/flat-files/indices/values) states history begins 14 February 2023 and file access is plan-dependent. Those are product-level statements, not per-record verification or evidence of preserved correction versions. The proposed original training period ends January 2020, so this cannot replace it. Moreover, next-day 11 a.m. Eastern is 15:00/16:00 UTC; Thursday's daily file is ordinarily unavailable at Friday 12:00 UTC through that file channel. Do not treat observation timestamps as earlier file availability or silently move origin/use a different lag. No API credentials, payment, bulk files or sample observations accessed.

### Nasdaq Data Link Barchart S&P index prices: insufficient timing evidence discovered

Search-returned official [product information](https://data.nasdaq.com/databases/BCIP) describes daily S&P-linked indices, a reporting lag under one day and history beginning August 2010. The directly opened page required JavaScript. This does not establish exact publication times, original versions or correction histories. A general [Nasdaq client point-in-time API feature](https://github.com/Nasdaq/data-link-python/blob/main/FOR_DEVELOPERS.md?plain=1) does not prove this particular product has a point-in-time dimension. Exact S&P 500 instrument, schema and availability need vendor confirmation. No subscription or API call attempted.

## Acquisition acceptance contract

Before approving a new Agent 1 adapter or using any candidate, verify a small sample entirely inside existing training dates, with:

1. Exact S&P 500 price index and units; no ETF, futures, total-return or constituent-series substitution.
2. Original as-disseminated value, observation/event time, credible first availability/distribution time, timezone, source identifiers and status indicating the official close where relevant.
3. Original/corrected versions with correction publication times and linkage, or equivalent auditable evidence proving the as-of view at each origin; documented historical coverage.
4. A cutoff-aware selection rule established before modelling; include an input only if its relevant version was available before the origin. End-of-day download dates and market close schedules alone cannot satisfy this rule.
5. Immutable raw responses, request parameters with credentials excluded, retrieval time, version/hash, quality checks and reproducible ingestion; no fabrication of missing availability fields.

For research source admission, an exchange/market event timestamp can be relevant evidence but is not automatically a dissemination or client-receipt timestamp. Exact intraday timestamps are not necessarily the only acceptable proof: a credible archived version known to exist before the origin can establish a conservative availability bound, provided it is supported rather than assumed. Existing Agent 3 input rules still require its declared verified fields and human source review.

Conclusion: identified plausible licensed archives, with LSEG Tick History and direct S&P delivery the priority leads. No freely accessible full-2010-history dataset with verified original-publication/correction evidence was established by this search. No candidate is admitted yet; validation remains suspended and final test unopened. The next concrete dependency is confirmation of university Tick History or S&P Data Services access and a documented training-period sample. Do not request a new dataset or build an adapter by silently assuming the existing Workspace key covers these products.

No code changes, downloads, tests of vendor sample data or publication are claimed. The CLI list call and document searches are the actual tools used. This source shortlist and negative eligibility findings are preserved locally and can be shared with the team only under publication consent.
