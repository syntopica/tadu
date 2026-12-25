from datetime import date
from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.task_backlog_findings import task_backlog_findings

TODAY = date(2026, 11, 16)


def codes(root: Path) -> list[str]:
    return sorted(finding.code for finding in task_backlog_findings(root, TODAY))


def test_configuration_findings(tmp_path: Path) -> None:
    (tmp_path / ".tadu").mkdir()
    assert codes(tmp_path) == ["C001"]
    (tmp_path / ".tadu" / "tadu.json").write_text("{")
    assert codes(tmp_path) == ["C002"]
    (tmp_path / ".tadu" / "tadu.json").write_text('{"tadu": 2}')
    assert codes(tmp_path) == ["C002"]
    (tmp_path / ".tadu" / "tadu.json").write_bytes(b"\xff")
    assert codes(tmp_path) == ["E001"]


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        ("{", ["C002"]),
        ('{"tadu": 2}', ["C002", "C003", "J009", "J019"]),
        ('{"tadu": 2, "categories": {"docs": "Docs"}}', ["C003", "J008", "J009", "J019"]),
    ],
)
def test_a_bad_configuration_is_not_repeated_for_every_task(
    tmp_path: Path, config: str, expected: list[str]
) -> None:
    odd = {"category": "core", "type": "spike", "milestone": "v9"}
    archived = sample_task(2, "done", category="general")
    root = task_backlog(tmp_path, [sample_task(1, **odd), archived])
    [closed] = (root / ".tadu" / "closed").iterdir()
    year = root / ".tadu" / "archive" / str(archived["closed"])[:4]
    year.mkdir(parents=True)
    closed.rename(year / closed.name)
    (root / ".tadu" / "tadu.json").write_text(config)
    assert codes(root) == expected
