import pytest

from tadu.valid_glob import valid_glob


@pytest.mark.parametrize("pattern", ["reports/**/*.md", "*.md", "a/b"])
def test_relative_patterns_are_valid(pattern: str) -> None:
    assert valid_glob(pattern)


@pytest.mark.parametrize("pattern", ["", "/etc/*.md", "../x/*.md", "a/../b", "~/x"])
def test_absolute_empty_and_parent_patterns_are_invalid(pattern: str) -> None:
    assert not valid_glob(pattern)
