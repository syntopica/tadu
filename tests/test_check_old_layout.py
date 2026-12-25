from pathlib import Path

from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.check_old_layout import check_old_layout


def test_only_a_backlog_out_of_place_is_reported(tmp_path: Path) -> None:
    assert check_old_layout(task_backlog(tmp_path / "new", [sample_task(1)])) == ()
    root = legacy_backlog(tmp_path / "old", [sample_task(1)])
    (finding,) = check_old_layout(root)
    assert (finding.code, finding.severity, finding.path) == ("C008", "warning", str(root))
    assert "tadu migrate --write" in finding.message
