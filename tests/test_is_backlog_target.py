from pathlib import Path

import pytest
from legacy_backlog import legacy_backlog

from tadu.is_backlog_target import is_backlog_target


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("TODO.md", True),
        ("todo_log.md", True),
        (".tadu/tadu.json", True),
        (".TADU/AGENTS.md", True),
        ("docs/TODO.md", False),
        ("AGENTS.md", False),
        ("todo/AGENTS.md", False),
    ],
)
def test_the_files_of_a_backlog(tmp_path: Path, name: str, expected: bool) -> None:  # noqa: FBT001 - a parameter of the table
    root = tmp_path.resolve()
    assert is_backlog_target(root / name, root) is expected


def test_the_folder_a_backlog_had_before(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, []).resolve()
    assert is_backlog_target(root / "todo" / "notes.md", root)
