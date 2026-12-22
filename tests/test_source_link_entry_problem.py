import pytest

from tadu.source_link_entry_problem import source_link_entry_problem


@pytest.mark.parametrize(
    ("mode", "name", "reason"),
    [
        ("100644", "a.json", None),
        ("100755", "a.json", None),
        ("120000", "a.json", "not a regular file"),
        ("160000", "a.json", "not a regular file"),
        ("040000", "old", "not a regular file"),
        ("100644", "a.txt", "not a .json file"),
        ("100644", "a\ufffd.json", "its name is not plain UTF-8 text"),
        ("100644", "a\n.json", "its name is not plain UTF-8 text"),
    ],
)
def test_by_mode_and_name(mode: str, name: str, reason: str | None) -> None:
    assert source_link_entry_problem(mode, name) == reason
