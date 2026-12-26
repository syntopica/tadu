"""A copy a stopped move left in one repository stops a move to another one."""

from pathlib import Path

import pytest
from sample_task import sample_id
from stopped_before_closing import stopped_before_closing
from task_backlog import task_backlog
from two_backlogs import backlog_tasks, two_backlogs

from tadu.cli import main
from tadu.operation_host import OperationHost
from tadu.run_operation import run_operation
from tadu.scope import Scope
from tadu.stable_task_id import stable_task_id

ID = sample_id(1)
NEW = stable_task_id("move", ID)


def move(api: Path, to: Path) -> int:
    return main(["move", ID, "--root", str(api), "--to", str(to), "--write"])


def stopped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path, Path]:
    """`api` with the task still open, `shop` with its copy, and `blog`."""
    api, shop = two_backlogs(tmp_path)
    blog = task_backlog(tmp_path / "blog", [])

    with stopped_before_closing(monkeypatch):
        move(api, shop)
    return api, shop, blog


def test_a_third_repository_is_refused_until_the_copy_is_solved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop, blog = stopped(tmp_path, monkeypatch)
    copy = shop / ".tadu" / "open" / f"{NEW}.json"
    assert move(api, blog) == 2
    said = capsys.readouterr().err
    assert f"a move of t-00000001 to {shop} stopped halfway" in said
    assert f"delete {copy}" in said
    assert backlog_tasks(blog) == {}
    copy.unlink()
    assert move(api, blog) == 0
    assert list(backlog_tasks(blog)) == [f"open/{NEW}.json"]


@pytest.mark.parametrize("damaged", [True, False])
def test_a_tool_call_is_not_told_where_the_copy_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, damaged: bool
) -> None:
    api, shop, blog = stopped(tmp_path, monkeypatch)
    if damaged:
        (shop / ".tadu" / "open" / f"{NEW}.json").write_text("{")
    host = OperationHost(Scope((str(api), str(blog))), "write", main)
    given = {"ids": [ID], "repository": "api", "to": "blog"}
    code, out, said = run_operation("move", given, host)
    assert (code, "to another repository stopped halfway" in said) == (2, True)
    assert str(shop) not in out + said


def test_the_same_repository_finishes_it_and_forgets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, private_state_dir: Path
) -> None:
    api, shop, _ = stopped(tmp_path, monkeypatch)
    (kept,) = (private_state_dir / "moves").iterdir()
    assert move(api, shop) == 0
    assert not kept.exists()


@pytest.mark.parametrize("text", ["[]", "{", '{"to": 1}'])
def test_a_file_that_says_nothing_stops_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, private_state_dir: Path, text: str
) -> None:
    api, _, blog = stopped(tmp_path, monkeypatch)
    (kept,) = (private_state_dir / "moves").iterdir()
    kept.write_text(text)
    assert move(api, blog) == 0


def test_a_state_directory_that_cannot_be_written_only_warns(
    tmp_path: Path, private_state_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (private_state_dir / "moves").write_text("a file")
    api, shop = two_backlogs(tmp_path)
    assert move(api, shop) == 0
    assert "note: where it goes was not saved" in capsys.readouterr().err
