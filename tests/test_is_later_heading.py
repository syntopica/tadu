from datetime import date

import pytest

from tadu.is_later_heading import is_later_heading


@pytest.mark.parametrize(
    ("text", "later"),
    [
        ("2026-11", True),
        ("2026-10", False),
        ("2026-10-20 - release", True),
        ("2026-10-19", False),
        ("2025-12", False),
        ("Notes", False),
    ],
)
def test_months_and_days_are_compared_as_far_as_they_go(text: str, later: bool) -> None:  # noqa: FBT001 - a case's answer
    assert is_later_heading(text, date(2026, 10, 19)) is later
