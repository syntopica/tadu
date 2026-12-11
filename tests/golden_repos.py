import json
from pathlib import Path

from tadu.canonical_task_text import canonical_task_text
from tadu.task_location import task_location

FORMAT1_FIRST_ID = "t-00000000-0000-4000-8000-000000000101"
FORMAT2_FIRST_ID = "t-00000000-0000-4000-8000-000000000201"

TODO = f"""# TODO

## General

- [ ] Draft the onboarding guide.

  ID: {FORMAT1_FIRST_ID}

  Priority: high

  Labels: docs

- [~] Review the export format.

  ID: t-00000000-0000-4000-8000-000000000102

  Depends on: {FORMAT1_FIRST_ID}

## Billing

- [!] Wait for the carrier key.

  ID: t-00000000-0000-4000-8000-000000000103

  Kind: waiting
"""

LOG = """# TODO Log

<!-- tadu:log v1 since 2026-01-01 -->

## 2026

### 2026-10

- [x] 2026-10-21 — **General:** Export the lock file.

  ID: t-00000000-0000-4000-8000-000000000104
  - Result: Exported with hashes.
  - Evidence: CI passes

- [-] 2026-10-12 — Recommend a merge driver.

  ID: t-00000000-0000-4000-8000-000000000105
  - Resolution: Rejected, entries interleave.
"""


def task(number: int, title: str, state: str, **extra: object) -> dict[str, object]:
    return {
        "tadu": 2,
        "id": f"t-00000000-0000-4000-8000-000000000{number}",
        "title": title,
        "state": state,
        "category": "core",
        "type": "feature",
        "priority": "normal",
        "created": "2026-11-01",
        **extra,
    }


def format2_tasks() -> list[dict[str, object]]:
    return [
        task(201, "Draft the onboarding guide", "pending", priority="high", labels=["docs"]),
        task(202, "Review the export format", "in_progress", blocked_by=[FORMAT2_FIRST_ID]),
        task(
            203,
            "Keep a vendor note",
            "pending",
            **{"x-vendor": {"x-ticket": "V-1", "plain": [1, 2]}, "unknown_key": "kept"},
        ),
        task(
            204,
            "Export the lock file",
            "done",
            closed="2026-10-21",
            result="Exported.",
            evidence=["CI passes"],
        ),
        task(
            205,
            "Recommend a merge driver",
            "cancelled",
            closed="2026-10-12",
            resolution="Rejected.",
        ),
        task(
            206,
            "Retire the old importer",
            "done",
            closed="2025-01-05",
            result="Removed.",
            evidence=["CI passes"],
        ),
    ]


def format1_repo(tmp: Path) -> Path:
    """A Markdown backlog: open items in three states, a closed log with a legacy entry."""
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "TODO.md").write_text(TODO, encoding="utf-8")
    (tmp / "TODO_LOG.md").write_text(LOG, encoding="utf-8")
    return tmp


def format2_repo(tmp: Path) -> Path:
    """A task-file backlog: open, closed and archived tasks, extension keys, one newer file."""
    config = {"tadu": 2, "categories": {"core": "Core", "general": "General", "billing": "Billing"}}
    todo = tmp / "todo"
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
