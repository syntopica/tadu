"""A blocker in a state tadu does not know is not closed."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_it_holds_the_task_that_waits_on_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    waits = sample_task(1, blocked_by=[sample_id(2)])
    root = task_backlog(tmp_path, [waits, sample_task(2)])
    blocker = root / ".tadu/open" / f"{sample_id(2)}.json"
    blocker.write_text(blocker.read_text().replace('"pending"', '"paused"'))
    assert main(["claim", sample_id(1), "--as", "ana", "--root", str(root)]) == 2
    assert "not closed yet" in capsys.readouterr().err
