"""With a workspace, or from a server, --to is a repository of the scope and nothing else."""

import json
from pathlib import Path

import pytest
from board_server import post, serve_board
from fake_github import fake_github
from sample_task import sample_id
from team_board import serve_team_board, sign_in_as
from test_team_board_calls import answer, operate
from two_backlogs import backlog_tasks, two_backlogs

from tadu.cli import main
from tadu.operation_host import OperationHost
from tadu.run_operation import run_operation
from tadu.scope import Scope
from tadu.stable_task_id import stable_task_id

ID = sample_id(1)
NEW = f"open/{stable_task_id('move', ID)}.json"
CALL: dict[str, object] = {"ids": [ID], "repository": "api", "to": "shop"}


def workspace(tmp_path: Path, access: str = "write") -> tuple[Path, Path]:
    api, shop = two_backlogs(tmp_path)
    (tmp_path / "tadu-workspace.toml").write_text(
        'version = 1\n[[repository]]\nkey = "api"\n'
        f'[[repository]]\nkey = "shop"\naccess = "{access}"\n'
    )
    paths = f"api = {json.dumps(str(api))}\nshop = {json.dumps(str(shop))}\n"
    (tmp_path / "tadu-workspace.local.toml").write_text(f"version = 1\n[paths]\n{paths}")
    return api, shop


def test_the_command_takes_workspace_keys(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, shop = workspace(tmp_path)
    argv = ["move", ID, "--workspace", str(tmp_path), "--repository", "api", "--write", "--to"]
    assert main([*argv, "nowhere"]) == 2
    said = capsys.readouterr().err
    assert ("nowhere" in said, "--repository" in said) == (True, False)
    assert main([*argv, "shop"]) == 0
    assert list(backlog_tasks(shop)) == [NEW]


def test_a_repository_that_may_only_be_read_gets_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, shop = workspace(tmp_path, "read")
    argv = ["move", ID, "--workspace", str(tmp_path), "--repository", "api", "--to", "shop"]
    assert main([*argv, "--write"]) == 2
    assert "read" in capsys.readouterr().err
    assert backlog_tasks(shop) == {}


def test_a_tool_call_stays_inside_the_scope_of_the_server(tmp_path: Path) -> None:
    api, shop = two_backlogs(tmp_path / "a")
    outside, _ = two_backlogs(tmp_path / "b", [])
    host = OperationHost(Scope((str(api), str(shop))), "write", main)
    code, _, said = run_operation("move", CALL | {"to": str(outside)}, host)
    assert (code, str(outside) in said) == (2, True)
    assert backlog_tasks(outside) == {}
    assert run_operation("move", CALL | {"preview": True}, host)[0] == 0
    assert backlog_tasks(shop) == {}
    assert run_operation("move", CALL, host)[0] == 0
    assert list(backlog_tasks(shop)) == [NEW]


def test_the_board_moves_a_task(tmp_path: Path) -> None:
    _, shop = workspace(tmp_path)
    with serve_board(tmp_path, allow="write") as board:
        reply = post(board, "/api/op/move", json.dumps(CALL).encode())
    assert json.loads(reply.body)["code"] == 0
    assert list(backlog_tasks(shop)) == [NEW]


@pytest.mark.parametrize("preview", [True, False])
def test_a_team_board_refuses_it(tmp_path: Path, *, preview: bool) -> None:
    api, shop = workspace(tmp_path)
    before = backlog_tasks(api)
    file = tmp_path / "tadu-workspace.toml"
    for key in ("api", "shop"):
        named = f'key = "{key}"\n'
        remote = f'{named}remote = "https://github.com/acme/{key}"\n'
        file.write_text(file.read_text().replace(named, remote))
    with (
        fake_github({"bo": {"acme/api", "acme/shop"}}) as github,
        serve_team_board(tmp_path, github, allow="write") as board,
    ):
        call = CALL | {"preview": preview}
        said = answer(operate(board, "move", call, sign_in_as(board, "bo")))
    assert (said["code"], "a move changes two repositories" in str(said["errors"])) == (2, True)
    assert str(tmp_path) not in str(said)
    assert (backlog_tasks(api), backlog_tasks(shop)) == (before, {})
