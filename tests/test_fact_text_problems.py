import pytest

from tadu.fact_text_problems import fact_text_problems

GOOD: dict[str, object] = {"tadu": 2, "title": "t", "statement": ["s"], "created_by": "agent:x"}


def test_clean_and_absent() -> None:
    assert fact_text_problems(GOOD) == ()
    assert fact_text_problems({}) == ()


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("tadu", True),
        ("tadu", 3),
        ("tadu", "2"),
        ("tadu", 2.0),
        ("title", " "),
        ("title", "a\nb"),
        ("title", 4),
        ("statement", []),
        ("statement", "s"),
        ("statement", [1]),
        ("created_by", ""),
        ("created_by", 3),
    ],
)
def test_bad_values(key: str, value: object) -> None:
    got = fact_text_problems({**GOOD, key: value})
    assert len(got) == 1
    assert got[0].startswith(f"{key}: ")
