from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main


@pytest.mark.parametrize("key", ["t-0000000?", "t-00000001*", "t-0000000[1]"])
def test_a_key_is_not_a_pattern(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], key: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    assert main(["set", key, "priority=high", "--root", str(root), "--write"]) == 2
    assert capsys.readouterr().err == f"tadu set: {key}: no such task\n"
