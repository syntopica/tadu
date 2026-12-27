from pathlib import Path

import pytest
from fact_add_argv import fact_add_argv
from fact_dir import fact_dir
from git_repo import git_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.link_refusal import link_refusal


def test_folders_without_links(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    assert link_refusal(tmp_path, [tmp_path / "a", tmp_path / "missing"]) is None


def test_the_first_link_is_named_from_the_root(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "b").symlink_to(tmp_path)
    why = "a/b is a symbolic link; replace it with what it points to"
    assert link_refusal(tmp_path, [tmp_path / "a"]) == why


@pytest.mark.parametrize(
    "argv",
    [
        ["add", "{root}", "--title", "New"],
        ["set", sample_id(1), "priority=high", "--root", "{root}"],
        ["claim", sample_id(1), "--as", "bob", "--root", "{root}"],
        ["close", "{root}", "--id", sample_id(1), "--evidence", "ok"],
        ["fmt", "{root}"],
        ["archive", "{root}"],
        ["init", "{root}"],
        ["migrate", "{root}"],
        ["migrate", "{root}", "--recover"],
    ],
    ids=" ".join,
)
def test_no_command_writes_through_a_linked_folder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
) -> None:
    real = task_backlog(tmp_path / "real", [sample_task(1)])
    root = tmp_path / "linked"
    root.mkdir()
    (root / ".tadu").symlink_to(real / ".tadu")
    if argv[0] == "migrate":
        (root / "TODO.md").write_text("# TODO\n\n## Core\n\n- [ ] **New** - here\n")
    before = {path: path.read_bytes() for path in real.rglob("*") if path.is_file()}
    command = [part.replace("{root}", str(root)) for part in argv]
    for options in ([], ["--write"]):
        assert main([*command, *options]) == 2
        assert ".tadu is a symbolic link" in capsys.readouterr().err
    assert {path: path.read_bytes() for path in real.rglob("*") if path.is_file()} == before
    assert not (root / "AGENTS.md").exists()


def test_a_linked_repository_is_written_to(tmp_path: Path) -> None:
    root = task_backlog(tmp_path / "real", [sample_task(1)])
    (tmp_path / "link").symlink_to(root)
    assert main(["add", str(tmp_path / "link"), "--title", "New", "--write"]) == 0


def test_no_fact_is_written_through_a_link(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = fact_dir(git_repo(tmp_path / "repo"))
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (folder / "open").symlink_to(elsewhere)
    assert main([*fact_add_argv(folder), "--write"]) == 1
    assert "open is a symbolic link" in capsys.readouterr().err
    assert list(elsewhere.iterdir()) == []
