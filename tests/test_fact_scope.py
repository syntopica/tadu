from pathlib import Path

import pytest
from fact_dir import fact_dir

from tadu.fact_scope import fact_scope
from tadu.fact_usage_error import FactUsageError


def test_the_collection_of_a_directory(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    assert fact_scope(str(directory)).directory == directory


def test_a_directory_without_a_manifest(fact_repo: Path) -> None:
    with pytest.raises(FactUsageError, match="tadu fact init"):
        fact_scope(str(fact_repo / "nothing"))


def test_outside_git(tmp_path: Path) -> None:
    with pytest.raises(FactUsageError, match="git checkout"):
        fact_scope(str(tmp_path))
