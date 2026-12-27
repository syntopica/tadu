from pathlib import Path

import pytest

from tadu.cli import main
from tadu.staging_refusal import staging_refusal


def test_what_a_stopped_migration_left_is_free_to_replace(tmp_path: Path) -> None:
    assert staging_refusal(tmp_path) is None
    staging = tmp_path / ".todo.migrating"
    (staging / "open").mkdir(parents=True)
    (staging / "tadu.json").write_text("{}")
    (staging / "open" / "t-1.json").write_text("{}")
    assert staging_refusal(tmp_path) is None


def test_a_file_or_a_link_is_not_a_staging_folder(tmp_path: Path) -> None:
    (tmp_path / ".todo.migrating").write_text("mine")
    assert staging_refusal(tmp_path) == (
        ".todo.migrating is not a folder of tadu; move it away first"
    )


def test_a_folder_of_someone_else_is_kept(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n## Core\n\n- [ ] A thing to do.\n")
    notes = tmp_path / ".todo.migrating" / "notes.txt"
    notes.parent.mkdir()
    notes.write_text("mine")
    assert main(["migrate", str(tmp_path), "--write"]) == 2
    assert ".todo.migrating/notes.txt is not a file of tadu" in capsys.readouterr().err
    assert notes.read_text() == "mine"
    assert not (tmp_path / ".tadu").exists()
