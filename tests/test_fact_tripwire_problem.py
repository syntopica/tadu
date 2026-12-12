import pytest

from tadu.fact_tripwire_problem import fact_tripwire_problem


def test_valid_pattern() -> None:
    assert fact_tripwire_problem(0, "(awaiting|pending).{0,80}letter") is None


def test_bad_patterns() -> None:
    assert (fact_tripwire_problem(2, "(") or "").startswith("tripwires[2]: ")
    assert fact_tripwire_problem(1, 3) == "tripwires[1]: must be a string"


@pytest.mark.parametrize("pattern", ["(a+)+$", "(a*)*", r"(\w+\s?)+$"])
def test_a_nested_quantifier_is_refused_with_a_way_out(pattern: str) -> None:
    problem = fact_tripwire_problem(0, pattern) or ""
    assert problem.startswith("tripwires[0]: ")
    assert "possessive quantifier" in problem
    assert "atomic group" in problem


@pytest.mark.parametrize("pattern", ["(a++)+", "(?>a+)+", "(a+)?"])
def test_a_possessive_quantifier_or_atomic_group_is_accepted(pattern: str) -> None:
    assert fact_tripwire_problem(0, pattern) is None


@pytest.mark.parametrize("pattern", ["a{99999999999}", "(a{1,1000000000000})"])
def test_a_huge_repeat_count_is_a_problem_not_a_crash(pattern: str) -> None:
    assert (fact_tripwire_problem(0, pattern) or "").startswith("tripwires[0]: ")
