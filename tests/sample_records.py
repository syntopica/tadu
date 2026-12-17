"""A valid finding and check of an invented matter, with every key."""

F = "f-aaaaaaaa-0000-4000-8000-000000000001"
N = "n-aaaaaaaa-0000-4000-8000-000000000001"
C = "c-aaaaaaaa-0000-4000-8000-000000000001"


def sample_finding() -> dict[str, object]:
    """It rests on `F` and `C`."""
    return {
        "tadu": 2,
        "id": N,
        "record": "finding",
        "subject": "deposit-return",
        "topic": "housing",
        "persons": ["tenant"],
        "statement": ["The deposit is due."],
        "strength": "firm",
        "favours": "neutral",
        "facts": [F],
        "checks": [C],
        "missing": ["The inventory"],
        "corrects": N.replace("1", "2"),
        "correction": "The date was misread.",
        "notes": ["n"],
        "links": ["l"],
        "created": "2026-05-01",
        "created_by": "agent:a",
        "reviewed": "2026-05-01",
        "reviewed_by": "agent:a",
        "seen": {F: "sha256:" + "0" * 64, C: "sha256:" + "0" * 64},
    }


def sample_check() -> dict[str, object]:
    """A search that found nothing."""
    return {
        "tadu": 2,
        "id": C,
        "record": "check",
        "subject": "objection",
        "topic": "housing",
        "persons": ["landlord"],
        "question": "Any objection?",
        "how": ["Search the mailbox"],
        "status": "not-found",
        "result": ["None."],
        "checked": "2026-05-01",
        "evidence": ["proof"],
        "notes": ["n"],
        "links": ["l"],
        "created": "2026-05-01",
        "created_by": "agent:a",
    }
