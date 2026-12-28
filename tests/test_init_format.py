from pathlib import Path

import pytest
from with_slashes import with_slashes

from tadu.cli import main
from tadu.init_format import init_format


def test_a_new_backlog_is_format_2_and_a_todo_md_stays_format_1(tmp_path: Path) -> None:
    assert init_format(None, str(tmp_path)) == "2"
    assert init_format("1", str(tmp_path)) == "1"
    (tmp_path / "TODO.md").write_text("# TODO\n")
    assert init_format(None, str(tmp_path)) == "1"
    (tmp_path / ".tadu").mkdir()
    (tmp_path / ".tadu" / "tadu.json").write_text('{"tadu": 2}\n')
    assert init_format(None, str(tmp_path)) == "2"


def test_init_in_a_repository_with_a_todo_md_completes_that_backlog(tmp_path: Path) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n- [ ] mine\n")
    assert main(["init", str(tmp_path), "--write"]) == 0
    assert (tmp_path / "TODO.md").read_text() == "# TODO\n\n- [ ] mine\n"
    assert (tmp_path / "TODO_LOG.md").is_file()
    assert not (tmp_path / ".tadu").exists()


def test_a_write_names_each_file_and_the_next_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["init", "--write"]) == 0
    assert with_slashes(capsys.readouterr().out).splitlines() == [
        "AGENTS.md: wrote the rule block that tells coding agents how to use tadu",
        ".tadu/tadu.json: created",
        'next: tadu add --title "What to do first" --write',
    ]
    assert main(["init", "--write"]) == 0
    assert with_slashes(capsys.readouterr().out).splitlines()[:2] == [
        "AGENTS.md: up to date",
        ".tadu/tadu.json: exists, left unchanged",
    ]
