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
        ("ia|\u0131a", True),
        ("\u0130a|\u0131a", True),
        ("sa|\u017fa", True),
        ("\u00e1a|ab", False),
        ("ab|", True),
        (r"ab|\wc", True),
        ("ab|(?:c)d|^e", True),
    ],
)
def test_alternatives_that_can_start_alike(pattern: str, *, overlap: bool) -> None:
    (_, (_, alternatives)) = parser.parse(pattern)[0]
    assert alternatives_overlap(alternatives) is overlap
