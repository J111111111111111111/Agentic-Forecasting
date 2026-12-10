"""Searchable source/card catalogue with versioned, hash-specific human review."""
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from .data import digest


DEFAULT_LIBRARY = Path(__file__).resolve().parents[2] / "methods_library"


def text_digest(path):
    """Canonical UTF-8/LF hash for version-controlled text, portable across Git CRLF checkouts."""
    return hashlib.sha256(Path(path).read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def search(query="", root=DEFAULT_LIBRARY):
    root = Path(root)
    words = query.lower().split()
    found = []
    for path in sorted((root / "cards").glob("*.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        text = json.dumps(card).lower()
        if all(w in text for w in words):
            card["content_sha256"] = text_digest(path)
            found.append(card)
    return found


def require_methods(ids, root=DEFAULT_LIBRARY):
    cards = {c["id"]: c for c in search(root=root)}
    seed_path = Path(root) / "initial_versions.json"
    initial = json.loads(seed_path.read_text()) if seed_path.exists() else {}
    for mid in ids:
        if mid not in cards:
            raise ValueError(f"Unknown method {mid}; create a pending review request")
        if initial.get(mid) != cards[mid]["content_sha256"]:
            ledger = Path(root) / "approvals" / f"{mid}-{cards[mid]['content_sha256']}.json"
            if not ledger.exists():
                raise ValueError(f"Method {mid} is pending human review")
    return [cards[mid] for mid in ids]


def propose(path, root=DEFAULT_LIBRARY):
    card = json.loads(Path(path).read_text(encoding="utf-8"))
    from .records import safe_name, write_json
    safe_name(card["id"])
    for key in ("name", "why_needed", "references", "limitations", "proposed_changes"):
        if not card.get(key):
            raise ValueError(f"Proposal requires {key}")
    pending = Path(root) / "pending_review"
    pending.mkdir(parents=True, exist_ok=True)
    destination = pending / f"{card['id']}-{digest(path)}.json"
    with destination.open("x", encoding="utf-8") as out:
        out.write(Path(path).read_text(encoding="utf-8"))
    return destination


def approve(path, reviewer, approved_hash, human_confirmed=False, root=DEFAULT_LIBRARY):
    # Deliberate human-operated CLI action; never called automatically by research.
    if human_confirmed is not True or not reviewer.strip() or digest(path) != approved_hash:
        raise ValueError("Human confirmation, reviewer and exact proposal hash required")
    from .records import safe_name, write_json
    card = json.loads(Path(path).read_text(encoding="utf-8"))
    safe_name(card["id"])
    if Path(path).resolve().parent != (Path(root) / "pending_review").resolve():
        raise ValueError("Approve only a pending-review file")
    # Promotion preserves the pending object and every approval version.
    card["review"] = {"status": "human_approved", "reviewer": reviewer,
                       "proposal_sha256": approved_hash}
    card_path = Path(root) / "cards" / f"{card['id']}.json"
    if card_path.exists():
        raise ValueError("Existing cards are immutable; use a distinct versioned method ID")
    card_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(card_path, card, exclusive=True)
    ledger = Path(root) / "approvals" / f"{card['id']}-{text_digest(card_path)}.json"
    ledger.parent.mkdir(parents=True, exist_ok=True)
    write_json(ledger, {"reviewer": reviewer, "approved_hash": approved_hash,
                        "accepted_card_hash": text_digest(card_path),
                        "timestamp": datetime.now(timezone.utc).isoformat()}, exclusive=True)
    return card_path
