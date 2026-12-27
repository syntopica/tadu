"""`untriaged` is a priority of a task: shown, filtered by and set; TODO.md has none."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_it_is_listed_and_filtered(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = str(task_backlog(tmp_path, [sample_task(1, priority="untriaged"), sample_task(2)]))
    for option in ("--priority", "--min-priority"):
        assert main(["list", root, "--json", option, "untriaged"]) == 0
        (line,) = capsys.readouterr().out.splitlines()
        assert json.loads(line)["priority"] == "untriaged"


def test_mark_sets_it_on_a_task_only(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(tmp_path / "tasks", [sample_task(1)])
    assert (
        main(["mark", str(root), "--id", sample_id(1), "--priority", "untriaged", "--write"]) == 0
    )
    assert '"untriaged"' in next((root / ".tadu/open").glob("*.json")).read_text()
    capsys.readouterr()
    markdown = tmp_path / "markdown"
    markdown.mkdir()
    (markdown / "TODO.md").write_text("- [ ] Item\n")
    assert main(["mark", str(markdown), "--match", "Item", "--priority", "untriaged"]) == 2
    assert "Priority is not one of" in capsys.readouterr().err
