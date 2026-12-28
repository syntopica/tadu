"""A task file never replaces another task, nor an edit made while the command ran."""

from pathlib import Path

import pytest
from needs_permission_bits import needs_permission_bits

import tadu.write_task_file
from tadu.create_file_exclusively import create_file_exclusively
from tadu.task_command_error import TaskCommandError
from tadu.task_file import TaskFile
from tadu.write_task_file import write_task_file


def held(path: Path, text: str) -> TaskFile:
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)
    return TaskFile(path, text, {}, writable=True)


def test_a_task_moves_and_replaces_only_the_copy_it_was_given(tmp_path: Path) -> None:
    old, copy = held(tmp_path / "open" / "t.json", "a"), held(tmp_path / "closed" / "t.json", "b")
    write_task_file(copy.path, "c", old, copy)
    assert (old.path.exists(), copy.path.read_text()) == (False, "c")


def test_a_file_that_appears_meanwhile_is_kept(tmp_path: Path) -> None:
    old, taken = held(tmp_path / "open" / "t.json", "a"), held(tmp_path / "closed" / "t.json", "b")
    with pytest.raises(TaskCommandError, match="another file appeared there"):
        write_task_file(taken.path, "c", old, None)
    assert (old.path.read_text(), taken.path.read_text()) == ("a", "b")


def test_an_edit_made_before_writes_nothing(tmp_path: Path) -> None:
    old = held(tmp_path / "open" / "t.json", "a")
    old.path.write_text("edited")
    with pytest.raises(TaskCommandError, match="changed since tadu read it"):
        write_task_file(old.path, "c", old, None)
    assert old.path.read_text() == "edited"


def test_an_edit_made_during_the_write_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old, target = held(tmp_path / "open" / "t.json", "a"), tmp_path / "closed" / "t.json"

    def edited_meanwhile(path: Path, text: str, *, mode: int | None = None) -> None:
        create_file_exclusively(path, text, mode=mode)
        old.path.write_text("edited")

    monkeypatch.setattr(tadu.write_task_file, "create_file_exclusively", edited_meanwhile)
    with pytest.raises(TaskCommandError, match="both are kept, merge them by hand"):
        write_task_file(target, "c", old, None)
    assert (old.path.read_text(), target.read_text()) == ("edited", "c")


@needs_permission_bits
def test_a_task_that_changes_folder_keeps_its_mode(tmp_path: Path) -> None:
    old, target = held(tmp_path / "open" / "t.json", "a"), tmp_path / "closed" / "t.json"
    old.path.chmod(0o600)
    write_task_file(target, "b", old, None)
    assert target.stat().st_mode & 0o777 == 0o600
