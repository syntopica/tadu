from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from two_backlogs import backlog_tasks, two_backlogs

from tadu.cli import main


def test_a_task_that_cannot_be_read_holds_a_move_back(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop = two_backlogs(tmp_path, [sample_task(1)])
    broken = f".tadu/open/{sample_id(2)}.json"
    (api / broken).write_text("{")
    argv = ["move", sample_id(1), "--root", str(api), "--to", str(shop), "--write"]
    assert main(argv) == 2
    said = capsys.readouterr().err
    assert said.startswith(f"tadu move: {api / broken}: not JSON (")
    assert said.endswith("; repair it first, as it may wait on a task that leaves\n")
    assert backlog_tasks(shop) == {}
