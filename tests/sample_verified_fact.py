from tadu.fact_seal import fact_seal

FACT_ID = "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01"


def sample_verified_fact() -> dict[str, object]:
    fact: dict[str, object] = {
        "tadu": 2,
        "id": FACT_ID,
        "record": "fact",
        "title": "The housing authority's letter was received",
        "state": "verified",
        "topic": "housing",
        "subject": "home",
        "predicate": "letter-received",
        "value": "2026-03-14",
        "as_of": "2026-03-14",
        "statement": ["The authority's letter was notified on 2026-03-14."],
        "sources": [
            {
                "kind": "document",
                "path": "home/letter.pdf",
                "sha256": "a" * 64,
                "quote": "notified on 14 March 2026",
                "checks": {"hash": "ok", "quote": "found"},
            }
        ],
        "tripwires": ["(awaiting|pending).{0,80}letter"],
        "created": "2026-12-12",
        "created_by": "agent:claude",
        "verified": "2026-12-12",
        "verified_by": "owner",
    }
    fact["seal"] = fact_seal({k: v for k, v in fact.items() if k != "seal"})
    return fact
