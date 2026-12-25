"""A change to a backlog keeps every word it does not replace, or is refused."""

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

import tadu.write_migration
from tadu.cli import main
from tadu.remove_unchanged import remove_unchanged
from tadu.stage_task_backlog import stage_task_backlog

ID = sample_id(1)
LOG = "# Log\n\n<!-- tadu:log v1 since 2026-01-01 -->\n"


def markdown(root: Path, todo: str, log: str = LOG) -> Path:
    (root / "TODO.md").write_text(todo)
    (root / "TODO_LOG.md").write_text(log)
    return root


def closed(root: Path) -> dict[str, object]:
    return dict(json.loads((root / f".tadu/closed/{ID}.json").read_text()))


def test_a_close_adds_to_the_evidence_a_task_holds(tmp_path: Path) -> None:
    tasks = [sample_task(1, evidence=["First run."])]
    root = task_backlog(tmp_path / "a", tasks)
    assert main(["close", str(root), "--id", ID, "--evidence", "Second run.", "--write"]) == 0
    assert closed(root)["evidence"] == ["First run.", "Second run."]
    root = task_backlog(tmp_path / "b", [{**tasks[0], "kind": "decision"}])
    assert main(["close", str(root), "--id", ID, "--decided", "Yes.", "--write"]) == 0
    assert closed(root)["evidence"] == ["First run.", "Decided; the answer is the result."]


@pytest.mark.parametrize(
    "case",
    [
        ("pending", "notes", ["set", ID, "notes+=Next.", "--root"]),
        ("pending", "labels", ["set", ID, "labels-=x", "--root"]),
        ("pending", "evidence", ["close", "--id", ID, "--evidence", "ok"]),
        ("done", "notes", ["reopen", ID, "--reason", "Broken.", "--root"]),
        ("done", "evidence", ["reopen", ID, "--reason", "Broken.", "--root"]),
    ],
)
@pytest.mark.parametrize("held", ["Written by hand.", ["Text.", 7]], ids=["text", "mixed"])
def test_a_list_field_that_holds_something_else_is_not_replaced(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    case: tuple[str, str, list[str]],
    held: object,
) -> None:
    state, key, argv = case
    root = task_backlog(tmp_path, [sample_task(1, state)])
    file = next((root / ".tadu").glob(f"*/{ID}.json"))
    file.write_text(json.dumps({**json.loads(file.read_text()), key: held}))
    before = file.read_text()
    assert main([*argv, str(root), "--write"]) == 2
    assert f"{key} holds something other than a list of text" in capsys.readouterr().err
    assert file.read_text() == before


def test_an_item_with_the_id_of_another_closed_one_is_not_taken_for_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items = f"- [ ] Ship the importer.\n\n  ID: {ID}\n\n- [ ] Write its guide.\n\n  ID: {ID}\n"
    root = markdown(tmp_path, items)

    def close(match: str, *extra: str) -> int:
        return main(["close", str(root), "--match", match, "--evidence", "ok", *extra, "--write"])

    assert close("importer") == 1  # doctor names the ID that is still open
    before = (root / "TODO.md").read_text()
    capsys.readouterr()
    assert close("guide") == 2
    error = capsys.readouterr().err
    assert "has the ID of another closed item, 'Ship the importer'" in error
    assert (root / "TODO.md").read_text() == before
    assert close("guide", "--title", "Ship the importer") == 0


def test_a_close_into_a_fence_the_log_leaves_open_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = markdown(tmp_path, "- [ ] Ship it.\n", f"{LOG}\n```sh\nmake\n")
    assert main(["close", str(root), "--match", "Ship", "--evidence", "ok", "--write"]) == 2
    assert "TODO_LOG.md leaves a code fence open" in capsys.readouterr().err
    assert (root / "TODO.md").read_text() == "- [ ] Ship it.\n"


@pytest.mark.parametrize(
    "argv",
    [
        ["add", "--title", "New"],
        ["mark", "--match", "Ship", "--priority", "high"],
        ["close", "--match", "Ship", "--evidence", "ok"],
    ],
    ids=["add", "mark", "close"],
)
def test_a_log_that_is_not_text_is_named(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
) -> None:
    root = markdown(tmp_path, "- [ ] Ship it.\n")
    (root / "TODO_LOG.md").write_bytes(b"# Log\n\xff\n")
    assert main([*argv, str(root), "--write"]) == 2
    assert "TODO_LOG.md: not valid UTF-8" in capsys.readouterr().err


type Step = Callable[[Path, tuple[dict[str, object], ...], str], Path]


def edited(todo: Path, step: Step) -> Step:
    """`step`, with an item added to TODO.md once it has run."""

    def run(root: Path, tasks: tuple[dict[str, object], ...], config: str) -> Path:
        done = step(root, tasks, config)
        todo.write_text(f"{todo.read_text()}- [ ] Added meanwhile.\n")
        return done

    return run


def test_a_file_edited_while_its_tasks_are_written_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = markdown(tmp_path, "- [ ] Ship it.\n")
    todo = root / "TODO.md"
    with monkeypatch.context() as patch:
        step = edited(todo, stage_task_backlog)
        patch.setattr(tadu.write_migration, "stage_task_backlog", step)
        assert main(["migrate", str(root), "--write"]) == 2
    assert "changed since tadu read it" in capsys.readouterr().err
    assert sorted(path.name for path in root.iterdir()) == ["TODO.md", "TODO_LOG.md"]
    with monkeypatch.context() as patch:

        def late(files: list[tuple[Path, str]]) -> bool:
            todo.write_text(f"{todo.read_text()}- [ ] Added at the end.\n")
            return remove_unchanged(files)

        patch.setattr(tadu.write_migration, "remove_unchanged", late)
        assert main(["migrate", str(root), "--write"]) == 2
    assert "changed while it was converted, so it was kept" in capsys.readouterr().err
    assert main(["migrate", str(root), "--write"]) == 0
    assert not todo.exists()
    texts = [path.read_text() for path in (root / ".tadu/open").iterdir()]
    for title in ("Ship it", "Added meanwhile", "Added at the end"):
        assert sum(title in text for text in texts) == 1


def test_a_file_that_is_gone_or_unreadable_is_not_removed(tmp_path: Path) -> None:
    kept = tmp_path / "TODO.md"
    kept.write_bytes(b"\xff")
    assert not remove_unchanged([(kept, "a"), (tmp_path / "TODO_LOG.md", "b")])
    assert kept.exists()


def test_a_completion_names_the_task_file_it_cannot_read(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    (root / f".tadu/open/{ID}.json").write_text("<<<<<<< HEAD\n")
    (root / "TODO.md").write_text(f"- [ ] Task 1\n\n  ID: {ID}\n")
    assert main(["migrate", str(root), "--write"]) == 2
    error = capsys.readouterr().err
    assert f"{ID}.json" in error
    assert "fix it first" in error
    assert (root / "TODO.md").exists()
