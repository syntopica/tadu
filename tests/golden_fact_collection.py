import json
from pathlib import Path

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_seal import fact_seal

FACT_ID = "f-00000000-0000-4000-8000-000000000301"
MANIFEST = {
    "tadu": 2,
    "record": "fact",
    "topics": {"housing": "Housing"},
    "predicates": {"letter-received": {"value": "date"}},
}


def golden_fact_collection(directory: Path) -> Path:
    """A clean collection with one verified fact backed by an attestation."""
    fact: dict[str, object] = {
        "tadu": 2,
        "id": FACT_ID,
        "record": "fact",
        "title": "The letter was received",
        "state": "verified",
        "topic": "housing",
        "subject": "home",
        "predicate": "letter-received",
        "value": "2026-11-01",
        "as_of": "2026-11-01",
        "statement": ["The letter was received on 2026-11-01."],
        "sources": [
            {"kind": "attestation", "by": "owner", "date": "2026-11-01", "quote": "I got it"}
        ],
        "created": "2026-11-02",
        "created_by": "agent:claude",
        "verified": "2026-11-02",
        "verified_by": "owner",
    }
    fact["seal"] = fact_seal(fact)
    (directory / "closed").mkdir(parents=True)
    (directory / "tadu-facts.json").write_text(json.dumps(MANIFEST), encoding="utf-8")
    (directory / "closed" / f"{FACT_ID}.json").write_text(
        canonical_fact_text(fact), encoding="utf-8"
    )
    return directory
