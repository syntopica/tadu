import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_assignees_that_are_no_list_are_refused_and_kept(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    file = root / ".tadu" / "open" / f"{sample_id(1)}.json"
    text = json.dumps({**sample_task(1), "assignees": "ana"})
    file.write_text(text)
    assert main(["claim", sample_id(1), "--as", "bo", "--root", str(root), "--write"]) == 2
    assert "assignees holds something other than a list" in capsys.readouterr().err
    assert file.read_text() == text
