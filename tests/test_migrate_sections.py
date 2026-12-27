"""What tadu migrate makes of the `##` sections of a format 1 file."""

import json
from pathlib import Path

import pytest

from tadu.cli import main
from tadu.migration_tasks import migration_tasks

ID = "t-3f2a1b4c-5d6e-4f70-8a91-b2c3d4e5f607"
YEARS = """# TODO

## 2024

- [ ] Renew the certificate

## 2025

### 2025-05

Plan of the year.
"""
YEAR_LOG = """# TODO Log

## 2024

### 2024-03

- [x] 2024-03-02 — Move the server
  - Evidence: it answers
"""


def test_a_year_is_a_section_of_todo_md_and_not_of_the_log(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text(YEARS)
    (tmp_path / "TODO_LOG.md").write_text(YEAR_LOG)
    assert main(["migrate", str(tmp_path), "--write"]) == 0
    out = capsys.readouterr().out
    assert "  TODO.md:7: ## 2025\n" in out
    assert "  TODO.md:9: ### 2025-05\n" in out
    assert "TODO_LOG.md:" not in out
    files = [json.loads(path.read_text()) for path in (tmp_path / ".tadu").rglob("t-*.json")]
    tasks = {task["title"]: task for task in files}
    assert tasks["Renew the certificate"]["category"] == "2024"
    assert tasks["Move the server"]["category"] == "general"
    assert tasks["2025-05"]["notes"][-3:] == ["### 2025-05", "", "Plan of the year."]
    assert len(tasks) == 4
    categories = json.loads((tmp_path / ".tadu" / "tadu.json").read_text())["categories"]
    assert categories["2024"] == "2024"
    main(["doctor", str(tmp_path)])
    assert ": error" not in capsys.readouterr().out


def test_the_prose_of_a_section_gives_its_first_task_no_values(tmp_path: Path) -> None:
    prose = [
        *("Priority: high", f"ID: {ID}", f"Depends on: {ID}", "Done when: all ship"),
        *("- Files: a.py", "Labels: bug"),
    ]
    text = "\n\n".join(prose)
    (tmp_path / "TODO.md").write_text(
        f"# TODO\n\n## Shipping\n\n{text}\n\n- [ ] First\n\n  Priority: low\n\n  Own note.\n"
    )
    (task,) = migration_tasks(tmp_path)[0]
    assert (task["priority"], task["type"], task["files"]) == ("low", "untriaged", [])
    assert (task["blocked_by"], task["done_when"]) == ([], [])
    assert task["id"] != ID
    assert task["notes"] == [*prose, "", "Own note."]


def test_the_prose_of_a_section_is_not_the_blocker_of_its_first_task(tmp_path: Path) -> None:
    (tmp_path / "TODO.md").write_text(
        "# TODO\n\n## Shipping\n\nShip in order.\n\n- [!] First\n\n  Waiting for Ana.\n"
    )
    (task,) = migration_tasks(tmp_path)[0]
    assert (task["blocker"], task["notes"]) == ("Waiting for Ana.", ["Ship in order."])
