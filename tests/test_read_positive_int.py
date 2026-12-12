import pytest

from tadu.read_positive_int import read_positive_int


@pytest.mark.parametrize("raw", [0, -1, True, 1.5, "3", None])
def test_not_a_positive_int_is_a_problem(raw: object) -> None:
    problems: list[str] = []
    assert read_positive_int(raw, "days", problems) is None
    assert problems == ["days: must be a positive whole number"]


def test_positive_int() -> None:
    problems: list[str] = []
    assert read_positive_int(7, "days", problems) == 7
    assert problems == []
