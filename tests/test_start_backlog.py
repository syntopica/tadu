from datetime import date
from pathlib import Path

import pytest
from task_backlog import task_backlog

from tadu.cli import main
from tadu.start_backlog import start_backlog

TODAY = date(2026, 12, 27)


def test_each_format_is_started(tmp_path: Path) -> None:
    for given, name in (("1", "TODO.md"), ("2", ".tadu/tadu.json")):
        root = tmp_path / given
        root.mkdir()
        assert start_backlog(str(root), None, given=given, write=True, today=TODAY) == 0
        assert (root / name).is_file()


@pytest.mark.parametrize("write", [[], ["--write"]])
def test_no_markdown_backlog_beside_a_task_backlog(
    tmp_path: Path, write: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path / "shop", [])
    before = sorted(root.rglob("*"))
    assert main(["init", str(root), "--format", "1", *write]) == 2
    assert "has a task backlog (format 2)" in capsys.readouterr().err
    assert sorted(root.rglob("*")) == before


@pytest.mark.parametrize("given", [[], ["--format", "1"], ["--format", "2"]])
def test_a_newer_backlog_is_left_alone(
    tmp_path: Path, given: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / ".tadu").mkdir()
    (tmp_path / ".tadu" / "tadu.json").write_text('{"tadu": 3}')
    assert main(["init", str(tmp_path), *given, "--write"]) == 2
    assert "upgrade tadu" in capsys.readouterr().err
    assert not (tmp_path / "AGENTS.md").exists()
