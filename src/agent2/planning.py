"""Bounded natural-language routing and explicit Agent 1 data requests."""
from .library import search


def plan(question):
    q = question.lower()
    terms = []
    for token, topic in (("momentum", "regression"), ("ridge", "ridge"), ("rolling", "walk"),
                         ("leak", "availability"), ("cross", "walk"), ("vix", "availability")):
        if token in q:
            terms.append(topic)
    cards = {c["id"]: c for term in terms or ["forecast"] for c in search(term)}
    unsupported = [name for name in ("arima", "xgboost", "random forest", "lstm", "var", "garch") if name in q]
    return {"question": question, "status": "proposed_not_executed",
            "methods": [{"id": c["id"], "name": c["name"], "implementation": c["implementation"]} for c in cards.values()],
            "executable_models": ["no_change", "ols", "ridge"],
            "requested_unimplemented": unsupported,
            "next_steps": ["Confirm market, contributor, horizon and authorised training-only dates",
                           "Inspect source cards and compare model assumptions",
                           "Supply exact Agent 1 snapshots, hashes, units and publication/revision evidence",
                           "Write a bounded experimental configuration, then run and check it",
                           "Record failed origins, alternatives and all attempted specifications"],
            "knowledge_gap": "Create a pending method/source proposal; do not claim implementation or trusted review" if unsupported else None,
            "warning": "Keyword routing is a proposal aid, not an autonomous literature reviewer. Codex must inspect original sources when needed."}


def data_request(author, start=None, end=None):
    return {"request_id": "EXP-001-training-inputs", "author": author,
            "status": "pending_human_submission", "market": "S&P 500 candidate",
            "variable": "Official S&P 500 price-index daily close, not ETF or total return",
            "preferred_provider": "Existing authorised Agent 1 Yahoo ^GSPC snapshot; official cross-check if available",
            "start": start, "end": end, "partition": "training_only",
            "fields": ["date", "value", "unit", "source", "available_at", "availability_status"],
            "required_artifacts": ["Training-only data.csv", "manifest.json with CSV SHA-256 and observation bounds",
                                   "quality.json", "permitted raw snapshot/provenance"],
            "publication_requirement": "Historical availability timestamps and revision/vintage evidence; otherwise exploratory only",
            "reason": "Five-session momentum versus no-change with Friday noon UTC origins and next-Friday close targets",
            "instructions": "Do not read validation/test periods or Model 2 downloads. Obtain explicit authorised training dates before acquisition."}
