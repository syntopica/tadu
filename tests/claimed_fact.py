from sample_fact_tree import fact


def claimed_fact(fact_id: str, **change: object) -> dict[str, object]:
    """A claimed sample fact: no verification keys."""
    out = fact(fact_id, state="claimed", **change)
    for key in ("verified", "verified_by", "seal"):
        out.pop(key, None)
    return out
