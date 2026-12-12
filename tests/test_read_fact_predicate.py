import pytest

from tadu.fact_predicate import FactPredicate
from tadu.read_fact_predicate import read_fact_predicate


def test_plain_and_enum_predicates() -> None:
    problems: list[str] = []
    assert read_fact_predicate({"value": "money", "stale_after_days": 30}, "p", problems) == (
        FactPredicate("money", (), 30)
    )
    enum = read_fact_predicate({"value": "enum", "values": ["a", "b"]}, "q", problems)
    assert enum == FactPredicate("enum", ("a", "b"), None)
    assert problems == []


@pytest.mark.parametrize(
    ("raw", "problem"),
    [
        ("x", "predicates.p: must be an object"),
        ({"value": "blob"}, "predicates.p.value: must be one of"),
        ({"value": "enum"}, "predicates.p.values: required for enum"),
        ({"value": "enum", "values": [1]}, "predicates.p.values: required for enum"),
        ({"value": "bool", "stale_after_days": 0}, "predicates.p.stale_after_days: must be"),
        ({"value": "bool", "mystery": 1}, "predicates.p.mystery: unknown key"),
    ],
)
def test_defects(raw: object, problem: str) -> None:
    problems: list[str] = []
    assert read_fact_predicate(raw, "p", problems) is None
    assert len(problems) == 1
    assert problems[0].startswith(problem)


def test_x_keys_are_allowed() -> None:
    problems: list[str] = []
    assert read_fact_predicate({"value": "bool", "x-note": 1}, "p", problems) is not None
    assert problems == []
