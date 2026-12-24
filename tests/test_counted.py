import pytest

from tadu.counted import counted


@pytest.mark.parametrize(("number", "said"), [(0, "0 tasks"), (1, "1 task"), (2, "2 tasks")])
def test_the_noun_agrees_with_the_number(number: int, said: str) -> None:
    assert counted(number, "task") == said


def test_a_plural_that_does_not_take_an_s() -> None:
    assert counted(1, "category", "categories") == "1 category"
    assert counted(3, "category", "categories") == "3 categories"
