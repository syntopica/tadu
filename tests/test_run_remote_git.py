import shutil
from collections.abc import Mapping
from pathlib import Path

import pytest

from tadu.finished_program import FinishedProgram
from tadu.history_error import HistoryError
from tadu.program_error import ProgramError
from tadu.run_remote_git import run_remote_git

Call = tuple[tuple[str, ...], Path, float, Mapping[str, str]]


def answer(monkeypatch: pytest.MonkeyPatch, result: FinishedProgram | ProgramError) -> list[Call]:
    seen: list[Call] = []

    def fake(
        argv: tuple[str, ...], cwd: Path, *, env: Mapping[str, str], **limits: float
    ) -> FinishedProgram:
        seen.append((argv, cwd, limits["seconds"], env))
        if isinstance(result, ProgramError):
            raise result
        return result

    monkeypatch.setattr("tadu.run_remote_git.run_program", fake)
    return seen


def test_git_never_waits_for_a_password(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_SSH_COMMAND", "invented-ssh")
    seen = answer(monkeypatch, FinishedProgram(0, b"ref\n", b""))
    assert run_remote_git(tmp_path, ("ls-remote", "origin")) == "ref\n"
    [(argv, cwd, seconds, env)] = seen
    assert env["GIT_TERMINAL_PROMPT"] == "0"
    assert env["LC_ALL"] == "C"
    assert env["GIT_SSH_COMMAND"] == "invented-ssh"
    assert seconds == 60
    assert (argv[1:], cwd) == (("ls-remote", "origin"), tmp_path)


def test_a_git_failure_gives_its_first_line(tmp_path: Path) -> None:
    with pytest.raises(HistoryError, match="not a git repository"):
        run_remote_git(tmp_path, ("fetch",))


def test_a_silent_failure_names_the_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer(monkeypatch, FinishedProgram(1, b"", b""))
    with pytest.raises(HistoryError, match="git push failed"):
        run_remote_git(tmp_path, ("push",))


def test_running_out_of_time_is_a_history_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer(monkeypatch, ProgramError("git: no answer within 5 seconds"))
    with pytest.raises(HistoryError, match="no answer within 5 seconds"):
        run_remote_git(tmp_path, ("fetch",), seconds=5)


def test_without_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(HistoryError, match="git is not installed"):
        run_remote_git(tmp_path, ("fetch",))
