import pytest

from tadu.glob_matches import glob_matches


@pytest.mark.parametrize(
    ("path", "pattern", "expected"),
    [
        ("a.md", "*.md", True),
        ("a/b.md", "*.md", False),
        ("a.md", "?.md", True),
        ("ab.md", "?.md", False),
        ("reports/a.md", "reports/**/*.md", True),
        ("reports/x/y/a.md", "reports/**/*.md", True),
        ("other/a.md", "reports/**/*.md", False),
        ("reports/old/a.md", "reports/old/**", True),
        ("reports/old/x/a.md", "reports/old/**", True),
        ("reports/old", "reports/old/**", False),
        ("x/y/a.md", "**/a.md", True),
        ("a.md", "**/a.md", True),
        ("a.md.bak", "*.md", False),
        ("a+b.md", "a+b.md", True),
    ],
)
def test_glob_matches(path: str, pattern: str, expected: bool) -> None:  # noqa: FBT001
    assert glob_matches(path, pattern) is expected
