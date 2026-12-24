import pytest

from tadu.fact_usage_error import FactUsageError
from tadu.placed_source import placed_source


@pytest.mark.parametrize(
    ("index", "expected"), [(None, ["a", "b", "x"]), (0, ["x", "b"]), (1, ["a", "x"])]
)
def test_where_it_goes(index: int | None, expected: list[object]) -> None:
    before: list[object] = ["a", "b"]
    assert placed_source(before, "x", index) == expected
    assert before == ["a", "b"]


@pytest.mark.parametrize("index", [-1, 2])
def test_a_number_no_source_has(index: int) -> None:
    with pytest.raises(FactUsageError, match=f"--replace {index}: the fact has 2 sources"):
        placed_source(["a", "b"], "x", index)
