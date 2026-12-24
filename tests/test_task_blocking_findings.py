from datetime import date
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.task_backlog_findings import task_backlog_findings

GONE = sample_id(9)


@pytest.mark.parametrize(
    ("task", "found"),
    [
        (
            sample_task(1, "blocked", blocked_by=[sample_id(2)]),
            {
                "J014": "no blocked_by task is open any more: move it to pending, or say what "
                "still blocks it in blocker"
            },
        ),
        (
            sample_task(1, blocked_by=[sample_id(3), GONE]),
            {
                "J012": f"blocked_by {GONE} is not a task of this backlog",
                "J015": f"pending but waits on open {sample_id(3)}; mark it blocked",
            },
        ),
        (
            sample_task(1, blocked_by=[GONE]),
            {"J012": f"blocked_by {GONE} is not a task of this backlog"},
        ),
    ],
)
def test_what_doctor_says_of_a_task_that_waits(
    tmp_path: Path, task: dict[str, object], found: dict[str, str]
) -> None:
    root = task_backlog(tmp_path, [task, sample_task(2, "done"), sample_task(3)])
    assert {f.code: f.message for f in task_backlog_findings(root, date(2026, 11, 16))} == found
