# Source access and limitations - 26 October 2026

Reviewer: Codex assisting Jimmy. Human/peer review pending. Browser lookup and Crossref metadata queries were performed during implementation; full texts were not inferred from successful DOI resolution.

| Sources | What was actually inspected | Limitation |
|---|---|---|
| REF-001 | [Author online textbook](https://otexts.com/fpp3/), chapter 5 sections 5.2, 5.8, 5.10; chapter 7 sections 7.1-7.3, 7.6, 7.9 | Online version changes; no claim to read the full book |
| REF-002, REF-003 | Springer title/author/edition metadata and contents listings; Crossref records | Subscription chapters not read |
| REF-004 | [JSTOR title record](https://www.jstor.org/stable/j.ctv14jx6sm), author publication listing; Crossref | 1994 original versus 2020 digital DOI date; substantive chapters not read |
| REF-005 | Publisher title metadata and DOI registry | Full book not read |
| REF-006 | [Author book site](https://otext.robjhyndman.com/expsmooth/) and contents listing; DOI registry | Listed chapters not read |
| REF-007 | [Author site](https://www.statlearning.com/) and edition metadata; DOI registry | Author-authorised download links identified, book not downloaded/read |
| REF-008 | Author landing page returned no extractable text; DOI registry checked title/authors | Relevant sections not reviewed |
| REF-009 | [Author/MIT Press book landing page](https://www.deeplearningbook.org/), authors/year and online access terms | Chapters not read; no redistribution |
| REF-010 | [Publisher entry](https://www.wiley.com/en-it/advances-in-financial-machine-learning-p-9781119482109) confirms title, author, 2018 and e-book ISBN | Candidate DOI registry returned HTTP error; not treated as verified DOI |
| REF-011, REF-012 | DOI registration metadata; publisher/search landing-page information | DOI redirect/full text not accessible through browsing tool |
| REF-013 | [Author preprint abstract](https://arxiv.org/abs/1603.02754) and conference DOI metadata | No full algorithm review or XGBoost implementation |
| REF-014 | [Author abstract and citation](https://robjhyndman.com/publications/cv-time-series/) | Conditional K-fold result for autoregression with uncorrelated errors is not general permission to shuffle finance data |
| REF-015 | [Institutional repository metadata/abstract](https://escholarship.org/uc/item/4w1110bb) and DOI registry | Direct page initially challenged automated browsing; indexed abstract accessible; 2016 online DOI date versus 2017 issue citation retained |
| REF-016, REF-017 | DOI registration metadata | Publisher full texts blocked; no test implementation or inference claim |
| REF-018 | [Author citation and abstract](https://robjhyndman.com/publications/another-look-at-measures-of-forecast-accuracy/) | Full arguments not reviewed |

Implementation-only supporting documentation: [Ridge objective](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html), [training-only preprocessing guidance](https://scikit-learn.org/stable/common_pitfalls.html). These supplement the academic catalogue; they are not substitutions for unread book chapters.

Project choices such as source authorisation, daily-close timestamp lower bounds, rejection of late labels and human review records are inspectable engineering policies. They are not asserted as quotations or verified prescriptions from inaccessible sources.
