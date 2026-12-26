"""doctor names a move that stopped before the task was closed where it was."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from stopped_before_closing import stopped_before_closing
from two_backlogs import two_backlogs

from tadu.cli import main
from tadu.stable_task_id import stable_task_id
from tadu.stopped_move_findings import stopped_move_findings

ID = sample_id(1)
NAME = f"{stable_task_id('move', ID)}.json"


def move(api: Path, shop: Path) -> int:
    return main(["move", ID, "--root", str(api), "--to", str(shop), "--write"])


def stopped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """`api` with two open tasks, and `shop` with the copy of the first."""
    api, shop = two_backlogs(tmp_path, [sample_task(1), sample_task(2)])
    with stopped_before_closing(monkeypatch):
        move(api, shop)
    return api, shop


@pytest.mark.parametrize("turned", [False, True])
def test_doctor_names_it_until_the_same_move_finishes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    turned: bool,
) -> None:
    api, shop = stopped(tmp_path, monkeypatch)
    # another machine, without the note of the move: the two backlogs are enough
    monkeypatch.setenv("TADU_STATE_DIR", str(tmp_path / "elsewhere"))
    roots = [str(shop), str(api)] if turned else [str(api), str(shop)]
    assert main(["doctor", *roots]) == 0
    (said,) = [line for line in capsys.readouterr().out.splitlines() if "W005" in line]
    assert f"{ID}.json" in said
    assert NAME in said
    assert f"run tadu move t-00000001 --root {api} --to {shop} again" in said
    assert move(api, shop) == 0
    capsys.readouterr()
    assert main(["doctor", *roots]) == 0
    assert "W005" not in capsys.readouterr().out


def test_one_backlog_alone_or_given_twice_says_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    api, _ = stopped(tmp_path, monkeypatch)
    assert stopped_move_findings((str(api),)) == []
    assert stopped_move_findings((str(api), f"{api}/../api")) == []
    assert stopped_move_findings(()) == []


def test_a_closed_file_beside_the_open_one_is_left_to_j007(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    api, shop = stopped(tmp_path, monkeypatch)
    closed = api / ".tadu" / "closed"
    closed.mkdir()
    (closed / f"{ID}.json").write_text("{}")
    assert stopped_move_findings((str(api), str(shop))) == []
