import json
from pathlib import Path

from golden_format2_tasks import format2_tasks
from golden_task import task

from tadu.canonical_task_text import canonical_task_text
from tadu.task_location import task_location


def format2_repo(tmp: Path) -> Path:
    """A task-file backlog: open, closed and archived tasks, extension keys, one newer file."""
    config = {"tadu": 2, "categories": {"core": "Core", "general": "General", "billing": "Billing"}}
    todo = tmp / ".tadu"
    todo.mkdir(parents=True, exist_ok=True)
    (todo / "tadu.json").write_text(json.dumps(config), encoding="utf-8")
    for item in format2_tasks():
        path = task_location(todo, item)
        if item["id"] == "t-00000000-0000-4000-8000-000000000206":
            path = todo / "archive" / "2025" / path.name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(canonical_task_text(item), encoding="utf-8")
    newer = task(207, "Written by a newer tadu", "pending") | {"tadu": 3}
    (todo / "open" / f"{newer['id']}.json").write_text(canonical_task_text(newer), encoding="utf-8")
    return tmp
