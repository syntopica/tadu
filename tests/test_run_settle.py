import json
from pathlib import Path

import pytest
from absolute_program import absolute_program
from adopt_argv import adopt_argv
from git_repo import commit, git
from provider_requests import provider_requests
from push_link import push_link
from settle_argv import settle_argv
from settle_task import settle_task
from settle_workspace import settle_workspace
from source_state import source_state
from source_workspace import WORKSPACE, source_workspace

import tadu.run_settle
from tadu.cli import main
from tadu.complete_link import complete_link
from tadu.operation_tools import operation_tools
from tadu.operations import OPERATIONS


def test_done_on_the_remote_completes_the_source(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = source_workspace(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    assert main([*adopt_argv(work), "--category", "sales", "--write"]) == 0
    shop = work.repositories["shop"]
    ((task,),) = [link.tasks for link in work.links()]
    close = ["close", str(shop), "--id", task.task, "--evidence", "sent", "--result", "Sent"]
    assert main([*close, "--write"]) == 0
    git(shop, "add", "-A")
    git(shop, "commit", "-q", "-m", "Close")
    git(shop, "push", "-q", "origin", "main")
    capsys.readouterr()
    assert main(settle_argv(work)) == 1
    assert "add --write" in capsys.readouterr().out
    assert source_state(work) == "open"
    assert main(settle_argv(work, "--write")) == 0
    assert capsys.readouterr().out == "mail:a: completed\n"
    assert source_state(work) == "completed"
    assert main(settle_argv(work, "--write")) == 0
    assert capsys.readouterr().out == ""
    operations = [request["operation"] for request in provider_requests(work)]
    assert operations.count("complete") == 1


def test_a_workspace_that_cannot_be_fetched_or_names_a_provider(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = settle_workspace(tmp_path)
    table = f'{WORKSPACE}[providers.mail]\ncommand = ["{absolute_program("false")}"]\n'
    commit(work.root, {"tadu-workspace.toml": table}, "Provider")
    git(work.root, "push", "-q", "origin", "main")
    assert main(settle_argv(work, "--write")) == 2
    assert "providers" in capsys.readouterr().err
    git(work.root, "remote", "set-url", "origin", str(tmp_path / "gone"))
    assert main(settle_argv(work, "--write", "--json")) == 2
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", "tadu settle: origin could not be reached\n")
    assert provider_requests(work) == []
    assert source_state(work) == "open"


def test_a_workspace_lost_before_a_completion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    open_item = {"state": "open", "revision": "r1"}
    work = source_workspace(tmp_path, {i: dict(open_item) for i in "abc"})
    for number, source_id in enumerate("abc", 1):
        task, linked = settle_task(number)
        work.push_task("shop", task)
        push_link(work, source_id, f"mail:{source_id}", linked)
    done: list[str] = []

    def lose_the_remote(*args: object) -> object:
        if done:
            git(work.root, "remote", "set-url", "origin", str(tmp_path / "gone"))
        done.append("")
        return complete_link(*args)  # type: ignore[arg-type]

    monkeypatch.setattr(tadu.run_settle, "complete_link", lose_the_remote)
    assert main(settle_argv(work, "--write", "--json")) == 2
    said = capsys.readouterr()
    rows = [json.loads(line) for line in said.out.splitlines()]
    assert [(row["source"], row["code"]) for row in rows] == [
        ("mail:a", "completed"),
        ("mail:b", "due"),
        ("mail:c", "due"),
    ]
    assert "origin could not be reached" in said.err
    assert [source_state(work, i) for i in "abc"] == ["completed", "open", "open"]
    assert len(done) == 2


def test_settle_is_a_command_of_the_command_line_only() -> None:
    assert "settle" not in OPERATIONS
    assert not [name for name in operation_tools("admin") if "settle" in name]
