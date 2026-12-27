"""A task that is in two files is not completed: one of them would be lost."""

import json
from pathlib import Path

import pytest
from old_migration import leftovers

from tadu.cli import main


def test_the_open_copy_edited_since_is_kept(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = leftovers(tmp_path)
    task = next((root / ".tadu" / "closed").glob("t-*.json"))
    twin = root / ".tadu" / "open" / task.name
    edited = {**json.loads(task.read_text()), "state": "pending", "notes": ["Edited since."]}
    twin.write_text(json.dumps(edited))
    assert main(["migrate", str(root), "--write"]) == 2
    assert f"are both {task.stem}; keep one of them first" in capsys.readouterr().err
    assert "Edited since." in twin.read_text()
    assert (root / "TODO.md").exists()
