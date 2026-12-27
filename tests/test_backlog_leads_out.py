from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.backlog_leads_out import backlog_leads_out


def test_a_backlog_of_real_files_stays_in(tmp_path: Path) -> None:
    root = task_backlog(tmp_path / "shop", [sample_task(1)])
    (root / "TODO.md").write_text("- [ ] One.\n")
    assert not backlog_leads_out(root, ".")
    assert not backlog_leads_out(root, "nowhere")


@pytest.mark.parametrize(
    "place",
    ["TODO.md", "TODO_LOG.md", ".tadu", ".tadu/open", ".tadu/open/t.json", "docs/todo-log/2025.md"],
)
def test_a_link_out_of_the_checkout_is_found(tmp_path: Path, place: str) -> None:
    root = tmp_path / "shop"
    link = root / place
    link.parent.mkdir(parents=True)
    link.symlink_to(tmp_path / "private")
    assert backlog_leads_out(root, ".")


def test_a_link_inside_the_checkout_stays_in(tmp_path: Path) -> None:
    root = tmp_path / "shop"
    (root / "docs").mkdir(parents=True)
    (root / "TODO.md").symlink_to(root / "docs" / "TODO.md")
    assert not backlog_leads_out(root, ".")
