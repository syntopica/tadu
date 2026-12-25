from pathlib import Path

import pytest

from tadu.backlog_move import BacklogMove
from tadu.plan_late_config import plan_late_config

KEPT = '{"tadu": 2, "categories": {"core": "Core", "docs": "Docs"}, "types": {"bug": "Bug"}}'


@pytest.mark.parametrize(
    ("late", "covered"),
    [
        (KEPT, True),
        ('{"tadu": 2, "categories": {"core": "Core"}}', True),
        ('{"tadu": 2, "categories": {"core": "Another"}}', False),
        ('{"tadu": 2, "categories": {"shop": "Shop"}}', False),
        ('{"tadu": 2, "stale_after_days": 3}', False),
        ('{"tadu": 2, "categories": []}', False),
        ("{", False),
        ("[]", False),
    ],
)
def test_only_a_config_that_adds_nothing_goes(tmp_path: Path, late: str, *, covered: bool) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text(late)
    new.write_text(KEPT)
    conflict = f"{old} says what {new} does not; merge it by hand"
    expected = BacklogMove(drops=(old,)) if covered else BacklogMove(conflicts=(conflict,))
    assert plan_late_config(old, new) == expected


def test_no_config_left(tmp_path: Path) -> None:
    assert plan_late_config(tmp_path / "none.json", tmp_path / "new.json") == BacklogMove()
