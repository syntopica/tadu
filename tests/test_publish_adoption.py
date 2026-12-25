from argparse import Namespace
from pathlib import Path

import pytest
from git_repo import commit, git
from sample_link import LINK
from source_workspace import source_workspace

from tadu.publish_adoption import publish_adoption

TASK = LINK.tasks[0]


def test_the_link_is_published(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {})
    args = Namespace(source="mail:a", workspace=work.root)
    assert publish_adoption(args, TASK, ".tadu/open/a.json", "r1")
    assert [(link.revision, link.tasks) for link in work.links()] == [("r1", (TASK,))]
    message = git(work.root, "log", "-1", "--format=%s", "origin/main")
    assert message == "chore: link a source to a task\n"


def test_an_invalid_link_pushed_meanwhile(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = source_workspace(tmp_path, {})
    commit(work.root, {"source-links/x.json": "{"}, "Bad")
    git(work.root, "push", "-q", "origin", "main")
    args = Namespace(source="mail:a", workspace=work.root)
    assert not publish_adoption(args, TASK, ".tadu/open/a.json", "r1")
    err = capsys.readouterr().err
    assert "x.json" in err
    assert f"--task {TASK.task}" in err
    assert "git push" not in err
    assert work.links() == ()
