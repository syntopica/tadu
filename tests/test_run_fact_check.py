from pathlib import Path

import pytest
from fact_add_argv import fact_add_argv
from fact_dir import fact_dir

from tadu.cli import main


def test_each_source_is_printed_and_nothing_is_written(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    (directory / "p.txt").write_text("notified on 14 March 2026")
    argv = [*fact_add_argv(directory), "--source-kind", "document", "--path", "p.txt"]
    main([*argv, "--quote", "notified on 14 march", "--write"])
    path = next((directory / "open").glob("f-*.json"))
    before = path.read_text()
    capsys.readouterr()
    assert main(["fact", "check", path.stem[:12], "--dir", str(directory)]) == 0
    assert capsys.readouterr().out == "0 document hash=ok quote=found reason='' code=-\n"
    assert path.read_text() == before
    (directory / "p.txt").write_text("changed")
    assert main(["fact", "check", path.stem, "--dir", str(directory)]) == 1
    assert "hash=differs quote=missing" in capsys.readouterr().out
    assert path.read_text() == before


def test_a_fact_without_sources(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    main([*fact_add_argv(directory), "--write"])
    path = next((directory / "open").glob("f-*.json"))
    capsys.readouterr()
    assert main(["fact", "check", path.stem, "--dir", str(directory)]) == 0
    assert capsys.readouterr().out == "tadu fact check: no sources\n"


def test_an_unreadable_fact_file_is_exit_one(
    fact_repo: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    directory = fact_dir(fact_repo)
    main([*fact_add_argv(directory), "--write"])
    path = next((directory / "open").glob("f-*.json"))
    capsys.readouterr()
    real, reads = Path.open, []

    def unreadable(self: Path, *args: object, **kwargs: object) -> object:
        if self == path:
            reads.append(self)
        if len(reads) > 1:  # it vanished after the index was read
            raise PermissionError(13, "Permission denied")
        return real(self, *args, **kwargs)  # type: ignore[call-overload]

    monkeypatch.setattr(Path, "open", unreadable)
    assert main(["fact", "check", path.stem, "--dir", str(directory)]) == 1
    assert "changed while tadu read it; run again" in capsys.readouterr().err
