"""A reopen stopped between its two writes is told from a stopped close, and finished by a retry."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main
from tadu.reopened_task import reopened_task

ID = sample_id(1)
SHORT = ID[:10]
DONE = sample_task(1, "done")
WHY = "Not done yet."


def stopped(root: Path, folder: str = "closed", **changed: object) -> list[str]:
    """Both files as the stopped reopen leaves them; the command that finishes it."""
    task_backlog(root, [reopened_task(DONE, WHY, "2026-11-02") | changed])
    path = root / ".tadu" / folder / f"{ID}.json"
    path.parent.mkdir(parents=True)
    path.write_text(canonical_task_text(DONE))
    return ["reopen", ID, "--root", str(root), "--reason"]


@pytest.mark.parametrize("folder", ["closed", "archive/2026"])
def test_every_command_names_the_reopen_and_running_it_again_finishes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], folder: str
) -> None:
    again = stopped(tmp_path, folder)
    advice = f"run tadu reopen {SHORT} again to finish it"
    assert main(["doctor", str(tmp_path)]) == 1
    assert advice in capsys.readouterr().out
    for command in (
        ["close", str(tmp_path), "--id", ID, "--evidence", "e", "--write"],
        ["set", ID, "priority=high", "--root", str(tmp_path), "--write"],
    ):
        assert main(command) == 2
        assert advice in capsys.readouterr().err
    assert main([*again, "Another reason."]) == 2
    assert f"half reopened for the reason {WHY!r}; give that reason" in capsys.readouterr().err
    assert main([*again, WHY]) == 0
    assert "would finish the stopped reopen of" in capsys.readouterr().out
    assert main([*again, WHY, "--write"]) == 0
    assert "finished the stopped reopen of" in capsys.readouterr().out
    assert not list((tmp_path / ".tadu" / folder).glob("*.json"))
    kept = json.loads((tmp_path / ".tadu" / "open" / f"{ID}.json").read_text())
    assert kept["notes"][0] == f"Reopened 2026-11-02: {WHY}"


def test_a_copy_changed_since_is_not_taken_for_a_stopped_reopen(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    again = stopped(tmp_path, priority="high")
    assert main([*again, WHY, "--write"]) == 2
    assert f"run tadu close --id {SHORT} again" in capsys.readouterr().err
    assert (tmp_path / ".tadu" / "closed" / f"{ID}.json").exists()


def test_an_archived_copy_no_stopped_command_explains_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    again = stopped(tmp_path, "archive/2026", priority="high")
    assert main([*again, WHY, "--write"]) == 2
    assert (
        f"{SHORT}: in several files: open/{ID}.json, archive/2026/{ID}.json; keep one"
        in capsys.readouterr().err
    )


def test_a_task_in_two_closed_folders_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    again = stopped(tmp_path)
    (tmp_path / ".tadu" / "open" / f"{ID}.json").unlink()
    twin = tmp_path / ".tadu" / "archive" / f"{ID}.json"
    twin.parent.mkdir()
    twin.write_text(canonical_task_text({**DONE, "state": "pending"}))
    assert main([*again, WHY, "--write"]) == 2
    assert f"{SHORT}: in several files: closed/" in capsys.readouterr().err
