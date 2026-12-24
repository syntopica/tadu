"""Every command that cannot change a closed task names the one that brings it back."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

SAID = 't-00000001 is done; tadu reopen t-00000001 --reason "<why>" brings it back\n'


@pytest.mark.parametrize(
    "argv",
    [
        ["claim", sample_id(1), "--as", "ana", "--root"],
        ["set", sample_id(1), "state=pending", "--root"],
        ["close", "--id", sample_id(1), "--evidence", "e"],
        ["mark", "--id", sample_id(1), "--priority", "high"],
    ],
)
def test_a_closed_task(tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: list[str]) -> None:
    root = task_backlog(tmp_path, [sample_task(1, "done")])
    assert main([*argv, str(root)]) == 2
    assert capsys.readouterr().err == f"tadu {argv[0]}: {SAID}"


def test_other_fields_of_a_closed_task_can_change(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(1, "done")])
    assert main(["set", sample_id(1), "result=Shipped.", "--root", str(root)]) == 0
