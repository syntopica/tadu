from re import _parser as parser  # type: ignore[attr-defined]

import pytest

from tadu.alternatives_overlap import alternatives_overlap


@pytest.mark.parametrize(
    ("pattern", "overlap"),
    [
        ("ab|cd", False),
        ("ab|cd|ef", False),
        ("ab|cd|ax", True),
        ("ab|Ac", True),
        ("ab|", True),
        (r"ab|\wc", True),
        ("ab|(?:c)d|^e", True),
    ],
)
def test_alternatives_that_can_start_alike(pattern: str, *, overlap: bool) -> None:
    (_, (_, alternatives)) = parser.parse(pattern)[0]
    assert alternatives_overlap(alternatives) is overlap
