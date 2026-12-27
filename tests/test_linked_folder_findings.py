from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.linked_folder_findings import linked_folder_findings


def test_a_backlog_without_links(tmp_path: Path) -> None:
    assert linked_folder_findings(task_backlog(tmp_path, [sample_task(1)]) / ".tadu") == ()


def test_each_link_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(tmp_path / "shop", [sample_task(1)])
    (tmp_path / "old").mkdir()
    link = root / ".tadu" / "archive"
    link.symlink_to(tmp_path / "old")
    (found,) = linked_folder_findings(root / ".tadu")
    assert (found.code, found.severity, found.path) == ("J027", "error", str(link))
    assert main(["doctor", str(root)]) == 1
    assert "error J027" in capsys.readouterr().out
