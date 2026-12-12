import pytest
from sample_fact_collection import sample_fact_collection
from sample_verified_fact import FACT_ID, sample_verified_fact

from tadu.fact_content_problems import fact_content_problems


def _problems(**changes: object) -> tuple[str, ...]:
    return fact_content_problems({**sample_verified_fact(), **changes}, sample_fact_collection())


def test_clean() -> None:
    assert _problems() == ()


@pytest.mark.parametrize(
    ("key", "value", "start"),
    [
        ("state", "done", "state: must be one of"),
        ("record", "task", "record: must be fact"),
        ("topic", "tax", "topic: not declared"),
        ("subject", "Home Page", "subject: must be a slug"),
        ("subject", "home\n", "subject: must be a slug"),
        ("subject", 4, "subject: must be a slug"),
        ("predicate", "nope", "predicate: not declared"),
        ("value", "2026-02-30", "value: must be of type date"),
        ("as_of", "2026-13-01", "as_of: must be a real day"),
        ("review_after", "soon", "review_after: must be a real day"),
        ("created", "x", "created: must be a real day"),
        ("tripwires", "x", "tripwires: must be a list"),
        ("tripwires", ["("], "tripwires[0]: "),
        ("tripwires", [3], "tripwires[0]: must be a string"),
    ],
)
def test_problem_names_key(key: str, value: object, start: str) -> None:
    assert any(p.startswith(start) for p in _problems(**{key: value}))


def test_undeclared_predicate_skips_value_check() -> None:
    assert _problems(predicate="nope") == ("predicate: not declared in the collection",)


def test_null_needs_supersedes_and_sources() -> None:
    assert _problems(value=None, supersedes=None) == ("value: null needs supersedes and sources",)
    assert _problems(value=None, supersedes=FACT_ID) == ()
    assert _problems(value=None, supersedes=FACT_ID, sources=[]) == (
        "value: null needs supersedes and sources",
    )


@pytest.mark.parametrize("bad", [["housing"], {"a": 1}, 3, None])
def test_unhashable_or_odd_topic_and_predicate_give_problems(bad: object) -> None:
    got = _problems(topic=bad, predicate=bad)
    assert "topic: not declared in the collection" in got
    assert "predicate: not declared in the collection" in got
