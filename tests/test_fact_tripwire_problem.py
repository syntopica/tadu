from tadu.fact_tripwire_problem import fact_tripwire_problem


def test_valid_pattern() -> None:
    assert fact_tripwire_problem(0, "(awaiting|pending).{0,80}letter") is None


def test_bad_patterns() -> None:
    assert (fact_tripwire_problem(2, "(") or "").startswith("tripwires[2]: ")
    assert fact_tripwire_problem(1, 3) == "tripwires[1]: must be a string"
