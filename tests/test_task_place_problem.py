from pathlib import Path

import pytest

from tadu.task_file import TaskFile
from tadu.task_place_problem import task_place_problem


@pytest.mark.parametrize(
    ("state", "folder", "reason"),
    [
        ("pending", "open", None),
        ("done", "closed", None),
        ("done", "archive/2025", None),
        ("done", "archive/2025/03", None),
        ("done", "open", "done task still in open/"),
        ("done", "backup", "done task in backup/"),
        ("done", "archive/2024", "archived under 2024 but closed 2025-03-04"),
    ],
)
def test_the_place(state: str, folder: str, reason: str | None) -> None:
    task: dict[str, object] = {"state": state, "closed": "2025-03-04"}
    assert task_place_problem(TaskFile(Path(folder, "t.json"), "", task, writable=True)) == reason
