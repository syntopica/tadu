from pathlib import Path

import pytest
from git_repo import commit, git, git_repo

from tadu.git_environment import git_environment
from tadu.git_output import git_output


def test_the_users_shell_cannot_change_what_tadu_reads(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LC_ALL", "es_ES.UTF-8")
    monkeypatch.setenv("GIT_LITERAL_PATHSPECS", "1")
    monkeypatch.setenv("GIT_DIR", "/elsewhere/.git")
    monkeypatch.setenv("GIT_HTTP_LOW_SPEED_TIME", "5")
    kept = git_environment({"GIT_OPTIONAL_LOCKS": "0"}, silent=False)
    assert (kept["LC_ALL"], kept["GIT_LITERAL_PATHSPECS"]) == ("C", "0")
    assert "GIT_DIR" not in kept
    assert kept["GIT_HTTP_LOW_SPEED_TIME"] == "5"  # theirs, since it decides no answer
    assert kept["GIT_OPTIONAL_LOCKS"] == "0"


def test_only_a_silent_command_may_not_ask(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_ASKPASS", "a-window")
    monkeypatch.delenv("GIT_TERMINAL_PROMPT", raising=False)
    asking, silent = git_environment(silent=False), git_environment(silent=True)
    assert (asking["GIT_ASKPASS"], asking.get("GIT_TERMINAL_PROMPT")) == ("a-window", None)
    assert (silent["GIT_ASKPASS"], silent["GIT_TERMINAL_PROMPT"]) == ("", "0")
    assert silent["SSH_ASKPASS_REQUIRE"] == "never"


def test_a_replaced_commit_is_read_as_it_was_made(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    made = commit(root, {"TODO.md": "made\n"}, "one")
    other = commit(root, {"TODO.md": "replaced\n"}, "two")
    git(root, "replace", made, other)
    assert git(root, "show", f"{made}:TODO.md") == "replaced\n"
    assert git_output(root, "show", f"{made}:TODO.md") == b"made\n"
