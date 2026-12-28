from pathlib import Path

import pytest

from tadu.cli import main


def test_version_prints_and_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.startswith("tadu ")


def test_doctor_on_an_empty_directory_exits_one(tmp_path: Path) -> None:
    assert main(["doctor", str(tmp_path)]) == 1


def test_sync_prints_the_diff_without_writing(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# A\n")
    assert main(["sync", str(tmp_path)]) == 0
    assert (tmp_path / "AGENTS.md").read_text() == "# A\n"


def test_init_writes_the_backlog(tmp_path: Path) -> None:
    assert main(["init", str(tmp_path), "--format", "1", "--write"]) == 0
    assert (tmp_path / "TODO.md").is_file()
    assert (tmp_path / "TODO_LOG.md").is_file()


def test_close_moves_an_item(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["init", str(tmp_path), "--format", "1", "--write"])
    with (tmp_path / "TODO.md").open("a", newline="\n") as handle:
        handle.write("\n- [ ] ship it\n")
    assert main(["close", str(tmp_path), "--match", "ship", "--evidence", "e", "--write"]) == 0
    capsys.readouterr()
    assert "ship it" in (tmp_path / "TODO_LOG.md").read_text()


def test_hook_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = __import__("io").TextIOWrapper(__import__("io").BytesIO(b"{}"), encoding="utf-8")
    monkeypatch.setattr("sys.stdin", stream)
    assert main(["hook", "claude"]) == 0
    assert capsys.readouterr().out == ""


def test_help_names_the_commands_for_each_request(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--help"])
    text = " ".join(capsys.readouterr().out.split())
    assert "next tasks an agent can do now without a person" in text
    assert "inbox what waits on a person" in text
    assert "urgent urgent or high priority items" in text


@pytest.mark.parametrize("name", ["1", "2"], ids=["TODO.md", "tasks"])
def test_a_text_that_is_not_unicode_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    assert main(["init", str(tmp_path), "--format", name, "--write"]) == 0
    before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
    # as Python reads an argument with a byte that is not UTF-8
    assert main(["add", str(tmp_path), "--title", "bad \udcff byte", "--write"]) == 2
    assert "tadu: a text is not valid Unicode" in capsys.readouterr().err
    assert {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()} == before
