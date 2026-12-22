import json
from argparse import Namespace
from datetime import date
from pathlib import Path

from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.write_adopted_task import write_adopted_task


def test_the_task_is_written_with_its_mark(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    args = Namespace(repository="shop", task=sample_id(1))
    task, mark, path = write_adopted_task(args, date(2025, 3, 4), root, None)
    assert task == sample_id(1)
    assert json.loads((root / path).read_text())["links"] == [mark]
