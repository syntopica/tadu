from pathlib import Path

import pytest

from tadu.fact_checkout import fact_checkout
from tadu.fact_usage_error import FactUsageError


def test_a_missing_directory_uses_its_nearest_parent(fact_repo: Path) -> None:
    assert fact_checkout(fact_repo / "not" / "yet").resolve() == fact_repo.resolve()


def test_outside_git_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(FactUsageError, match="not inside a git checkout"):
        fact_checkout(tmp_path / "facts")
