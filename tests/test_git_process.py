import os
import shutil
from pathlib import Path

import pytest

from tadu.git_process import git_process
from tadu.history_error import HistoryError


def test_runs_git_in_root(tmp_path: Path) -> None:
    with git_process(tmp_path, ("--version",)) as process:
        out, _ = process.communicate()
    assert out.startswith(b"git version")


def test_without_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(HistoryError, match="git is not installed"):
        git_process(tmp_path, ("--version",))


def test_a_folder_that_is_not_there_is_a_history_error(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    with pytest.raises(HistoryError) as caught:
        git_process(gone, ("--version",))
    assert isinstance(caught.value.__cause__, OSError)
    assert str(caught.value) == f"cannot run git in {gone}: {caught.value.__cause__.strerror}"


def test_an_added_environment_never_changes_the_locale(tmp_path: Path) -> None:
    env = {"LC_ALL": "es_ES.UTF-8", "GIT_AUTHOR_NAME": "Zoe", "GIT_AUTHOR_EMAIL": "z@example.com"}
    with git_process(tmp_path, ("var", "GIT_AUTHOR_IDENT"), env=env) as process:
        out, _ = process.communicate()
    assert out.startswith(b"Zoe ")
    with git_process(tmp_path, ("rev-parse", "HEAD"), env=env) as process:
        _, err = process.communicate()
    assert b"not a git repository" in err


@pytest.mark.parametrize(("terminal", "said"), [(True, "unset"), (False, "0")])
def test_git_may_ask_for_a_password_only_in_a_terminal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, terminal: bool, said: str
) -> None:
    monkeypatch.setattr(os, "isatty", lambda _: terminal)
    shown = "alias.shown=!echo ${GIT_TERMINAL_PROMPT-unset}"
    with git_process(tmp_path, ("-c", shown, "shown")) as process:
        out, _ = process.communicate()
    assert out.decode().strip() == said


def test_a_stalled_http_server_ends_the_command(tmp_path: Path) -> None:
    shown = "alias.shown=!echo $GIT_HTTP_LOW_SPEED_LIMIT $GIT_HTTP_LOW_SPEED_TIME"
    with git_process(tmp_path, ("-c", shown, "shown")) as process:
        out, _ = process.communicate()
    assert out.split() == [b"1", b"60"]


def test_the_shell_never_changes_how_git_reads_paths_or_history(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    names = [f"GIT_{kind}_PATHSPECS" for kind in ("LITERAL", "GLOB", "NOGLOB", "ICASE")]
    for name in names:
        monkeypatch.setenv(name, "1")
    shown = "alias.shown=!echo " + " ".join(f"${name}" for name in names)
    with git_process(tmp_path, ("-c", f"{shown} $GIT_NO_REPLACE_OBJECTS", "shown")) as process:
        out, _ = process.communicate()
    assert out.split() == [b"0", b"0", b"0", b"0", b"1"]


def test_no_window_asks_for_a_password_where_nobody_looks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(os, "isatty", lambda _: False)
    monkeypatch.setenv("GIT_ASKPASS", "ask-in-a-window")
    shown = 'alias.shown=!echo "[$GIT_ASKPASS]" $SSH_ASKPASS_REQUIRE'
    with git_process(tmp_path, ("-c", shown, "shown")) as process:
        out, _ = process.communicate()
    assert out.split() == [b"[]", b"never"]
