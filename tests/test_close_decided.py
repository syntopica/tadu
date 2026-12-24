"""A decision somebody made is closed as done, with the answer as its result."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

ID = sample_id(1)


def close(root: Path, *options: str) -> int:
    return main(["close", str(root), "--id", ID, *options, "--write"])


def test_the_answer_is_the_result(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(1, kind="decision")])
    assert close(root, "--decided", "Split the large charges.") == 0
    task = json.loads((root / "todo" / "closed" / f"{ID}.json").read_text())
    assert (task["state"], task["result"]) == ("done", "Split the large charges.")
    assert task["evidence"] == ["Decided; the answer is the result."]
    assert main(["doctor", str(root)]) == 0


@pytest.mark.parametrize("kind", ["task", "none"])
def test_only_a_decision_is_decided(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], kind: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, **{} if kind == "none" else {"kind": kind})])
    assert close(root, "--decided", "Yes.") == 2
    assert f"has kind {kind}: give --evidence" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("option", "why"),
    [
        (("--decided", "Yes."), "--decided is the result already"),
        (("--resolution", "No longer needed."), "a cancelled task has no result"),
        (("--duplicate-of", sample_id(2)), "a cancelled task has no result"),
    ],
)
def test_a_result_that_would_be_dropped_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: tuple[str, str], why: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, kind="decision"), sample_task(2)])
    assert close(root, *option, "--result", "Something else.") == 2
    assert why in capsys.readouterr().err


def test_a_decision_closed_as_dropped_says_so_and_can_be_put_right(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, kind="decision")])
    assert close(root, "--resolution", "Owner decided: split them.") == 0
    assert "this decision is now recorded as dropped" in capsys.readouterr().err
    assert close(root, "--decided", "Split them.") == 2
    assert "is already cancelled; tadu reopen brings it back" in capsys.readouterr().err
    assert main(["reopen", ID, "--root", str(root), "--reason", "It was decided.", "--write"]) == 0
    assert close(root, "--decided", "Split them.") == 0


def test_a_todo_file_takes_no_decided(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n- [ ] Pick a vendor\n")
    assert main(["close", str(tmp_path), "--match", "Pick", "--decided", "Acme."]) == 2
    assert "a TODO.md backlog takes no --decided" in capsys.readouterr().err
