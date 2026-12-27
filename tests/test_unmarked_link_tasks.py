"""A task moves only with the mark its source link expects."""

from pathlib import Path

import pytest
from adopt_argv import adopt_argv
from source_workspace import source_workspace

from tadu.cli import main


def test_a_task_with_another_mark_stays(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    assert main([*adopt_argv(work), "--write"]) == 0
    before = work.links()
    ((entry,),) = (link.tasks for link in before)
    shop = work.repositories["shop"]
    other = "links+=urn:uuid:11111111-1111-4111-8111-111111111111"
    edit = ["set", entry.task, f"links-={entry.mark}", other, "--root", str(shop), "--write"]
    assert main(edit) == 0
    capsys.readouterr()
    scope = ["--workspace", str(work.root), "--repository", "shop", "--to", "blog"]
    for options in ([], ["--write"]):
        assert main(["move", entry.task, *scope, *options]) == 2
        assert "lacks the urn:uuid: link" in capsys.readouterr().err
    assert (work.links(), work.open_tasks("blog")) == (before, [])
