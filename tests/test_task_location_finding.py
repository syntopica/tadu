from pathlib import Path

import pytest

from tadu.task_file import TaskFile
from tadu.task_location_finding import task_location_finding

CLOSED = "it belongs in closed/ or archive/2025/"


@pytest.mark.parametrize(
    ("state", "folder", "reason"),
    [
        ("pending", "open", None),
        ("done", "closed", None),
        ("done", "archive/2025", None),
        ("done", "archive/2025/03", None),
        ("pending", "closed", "pending task in closed/; it belongs in open/"),
        ("pending", "open/sub", "pending task in open/sub/; it belongs in open/"),
        ("pending", ".", "pending task in .tadu/; it belongs in open/"),
        ("done", "open", f"done task in open/; {CLOSED}"),
        ("done", "closed/2025", f"done task in closed/2025/; {CLOSED}"),
        ("done", "archive", f"done task in archive/; {CLOSED}"),
        ("done", "archive/2024", f"done task in archive/2024/; {CLOSED}"),
        ("done", "archive/2025/04", f"done task in archive/2025/04/; {CLOSED}"),
    ],
)
def test_the_folder_of_a_task(state: str, folder: str, reason: str | None) -> None:
    task: dict[str, object] = {"state": state, "closed": "2025-03-04"}
    file = TaskFile(Path(folder, "t.json"), "", task, writable=True)
    finding = task_location_finding(file, Path())
    assert (finding.message if finding else None) == reason
