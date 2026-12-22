from pathlib import Path

import pytest

from tadu.check_branch_name import check_branch_name
from tadu.history_error import HistoryError


def test_a_branch_name() -> None:
    check_branch_name(Path(), "release/2026")


@pytest.mark.parametrize("branch", ["-x", "a:b", "a..b", ""])
def test_what_is_not_one(branch: str) -> None:
    with pytest.raises(HistoryError, match="not a branch name"):
        check_branch_name(Path(), branch)
