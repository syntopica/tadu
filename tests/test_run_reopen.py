"""A closed task comes back as pending with its proof in its notes."""

import json
from pathlib import Path

import pytest
from local_today import local_today
from sample_task import sample_id, sample_task
from task_backlog import task_backlog
from with_slashes import with_slashes

from tadu.cli import main

ID = sample_id(1)
SHORT = ID[:10]


def reopen(root: Path, *options: str, reason: str = "Closed by mistake.") -> int:
    return main(["reopen", ID, "--root", str(root), "--reason", reason, *options])


def opened(root: Path) -> dict[str, object]:
    task: dict[str, object] = json.loads((root / ".tadu" / "open" / f"{ID}.json").read_text())
    return task


def test_a_done_task_moves_back_and_keeps_its_proof_in_the_notes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    held = {"notes": ["Old note."], "started": "2026-10-30", "assignees": ["ana"]}
    done = sample_task(1, "done", evidence=["CI green", "", "and by hand"], **held)
    root = task_backlog(tmp_path, [done])
    closed = root / ".tadu" / "closed" / f"{ID}.json"
    assert reopen(root) == 0
    assert capsys.readouterr().out == (
        f"tadu reopen: would reopen {SHORT} as pending -> .tadu/open/{ID}.json\n"
        "(dry run: add --write)\n"
    )
    assert closed.exists()
    assert reopen(root, "--write") == 0
    assert not closed.exists()
    assert opened(root) == {
        **sample_task(1),
        **held,
        "notes": [
            "Old note.",
            "",
            f"Reopened {local_today()}: Closed by mistake.",
            "- Was done, closed 2026-11-01.",
            "- Result: Done.",
            "- Evidence: CI green",
            "",
            "  and by hand",
        ],
    }
    assert main(["doctor", str(root)]) == 0
    claim = ["claim", ID, "--root", str(root), "--as", "bo", "--write"]
    assert main(claim) == 0
    assert main(["close", str(root), "--id", ID, "--evidence", "e", "--write"]) == 0


def test_an_archived_duplicate_keeps_its_resolution_and_link(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(2)])
    archived = root / ".tadu" / "archive" / "2026" / f"{ID}.json"
    archived.parent.mkdir(parents=True)
    archived.write_text(json.dumps(sample_task(1, "cancelled", duplicate_of=sample_id(2))))
    assert reopen(root, "--write") == 0
    assert not archived.exists()
    assert opened(root)["notes"] == [
        f"Reopened {local_today()}: Closed by mistake.",
        "- Was cancelled, closed 2026-11-01.",
        "- Resolution: Dropped.",
        f"- Duplicate of: {sample_id(2)}",
    ]


def test_tasks_it_waits_on_or_that_wait_on_it_are_reported_and_left_alone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    others = [
        sample_task(2, blocked_by=[ID]),
        sample_task(3, "blocked", blocked_by=[ID]),
        sample_task(4),
        sample_task(5),
    ]
    root = task_backlog(tmp_path, [sample_task(1, "done", blocked_by=[sample_id(4)]), *others])
    before = {p: p.read_text() for p in (root / ".tadu" / "open").iterdir()}
    assert reopen(root, "--write") == 0
    assert capsys.readouterr().out.splitlines()[1:] == [
        "  t-00000002 'Task 2' waits on this task but is pending: decide whether to block it",
        "  this task still waits on t-00000004 'Task 4': decide whether to block it",
    ]
    assert {p: p.read_text() for p in before} == before


@pytest.mark.parametrize(
    ("state", "reason", "why"),
    [
        ("in_progress", "Why.", f"{SHORT} is in_progress, not closed"),
        ("done", "  ", "--reason must not be blank"),
        ("done", "One.\nTwo.", "refused, the task would be invalid: notes"),
    ],
)
def test_what_is_refused(  # noqa: PLR0913, PLR0917 - the state, the reason and the message vary
    tmp_path: Path, capsys: pytest.CaptureFixture[str], state: str, reason: str, why: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, state)])
    assert reopen(root, "--write", reason=reason) == 2
    assert f"tadu reopen: {why}" in capsys.readouterr().err


@pytest.mark.parametrize("command", ["claim", "set", "reopen", "close"])
def test_a_file_that_is_not_json_is_named_instead_of_a_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    (root / ".tadu" / "open" / f"{ID}.json").write_text("{bad")
    given = {
        "claim": ["claim", ID, "--root", str(root), "--as", "bo"],
        "set": ["set", ID, "priority=low", "--root", str(root)],
        "reopen": ["reopen", ID, "--root", str(root), "--reason", "Why."],
        "close": ["close", str(root), "--id", ID, "--evidence", "e"],
    }
    assert main(given[command]) == 2
    assert f"open/{ID}.json: not JSON" in with_slashes(capsys.readouterr().err)


def test_the_log_of_a_todo_file_only_grows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n")
    assert reopen(tmp_path) == 2
    assert "a TODO.md backlog cannot reopen an item" in capsys.readouterr().err
