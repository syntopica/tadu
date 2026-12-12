import pytest

from tadu.is_fact_date import is_fact_date


@pytest.mark.parametrize("value", ["2026-02-28", "2028-02-29"])
def test_real_days(value: str) -> None:
    assert is_fact_date(value)


@pytest.mark.parametrize("value", ["2026-02-30", "2026-2-3", "20260203", 5, None, "2026-02-03\n"])
def test_refused(value: object) -> None:
    assert not is_fact_date(value)


def test_matching_shape_but_not_a_day() -> None:
    assert not is_fact_date("0000-00-00")
