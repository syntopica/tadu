import pytest

from tadu.invalid_may_hold import invalid_may_hold


@pytest.mark.parametrize(
    ("now", "first", "verdict"),
    [
        ({}, {}, "goes"),
        # it names this source, whenever it appeared
        ({"x": "mail:a"}, {"x": "mail:a"}, "held"),
        # its source cannot be read: only one that appeared since the first read counts
        ({"x": None}, {"x": None}, "goes"),
        ({"x": None}, {}, "held"),
        ({"y": None}, {"x": None}, "held"),
        ({"x": "mail:b"}, {}, "goes"),
    ],
)
def test_what_holds_a_source(
    now: dict[str, str | None], first: dict[str, str | None], verdict: str
) -> None:
    assert invalid_may_hold("mail:a", now, first) is (verdict == "held")
