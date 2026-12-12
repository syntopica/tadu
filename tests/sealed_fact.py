from sample_fact_tree import fact

from tadu.fact_seal import fact_seal


def sealed_fact(fact_id: str, **change: object) -> dict[str, object]:
    """A verified sample fact with `change` applied and its seal recomputed."""
    out = fact(fact_id, **change)
    out["seal"] = fact_seal(out)
    return out
