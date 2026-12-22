from pathlib import Path

import pytest
from git_repo import git
from settle_argv import settle_argv
from settle_workspace import settle_workspace

from tadu.cli import main
from tadu.read_settle_status import read_settle_status


def test_only_a_written_run_saves_its_result(
    tmp_path: Path, private_state_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = settle_workspace(tmp_path, auto=False)
    assert main(settle_argv(work)) == 1
    assert list(private_state_dir.iterdir()) == []
    assert main(settle_argv(work, "--write")) == 1
    saved = read_settle_status(work.root)
    assert saved is not None
    assert (saved.result, saved.links, saved.person) == ("ran", 1, 1)
    git(work.root, "remote", "set-url", "origin", str(tmp_path / "gone"))
    assert main(settle_argv(work, "--write")) == 2
    saved = read_settle_status(work.root)
    assert saved is not None
    assert (saved.result, saved.links, saved.person) == ("failed", 0, 0)
    capsys.readouterr()
