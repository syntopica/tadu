"""Several tasks move in one command, with the relations between them."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from two_backlogs import backlog_tasks, two_backlogs

import tadu.save_moves
from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main
from tadu.save_task import save_task
from tadu.stable_task_id import stable_task_id

ONE, TWO, THREE = sample_id(1), sample_id(2), sample_id(3)
NEW_ONE, NEW_TWO = stable_task_id("move", ONE), stable_task_id("move", TWO)


def move(api: Path, shop: Path, *options: str) -> int:
    return main(["move", *options, "--root", str(api), "--to", str(shop)])


def family() -> list[dict[str, object]]:
    """Task 2 waits on task 1, is part of it and mentions it; task 3 stands alone."""
    second = sample_task(2, "blocked", blocked_by=[ONE], parent=ONE, related=[ONE])
    return [sample_task(1), second, sample_task(3)]


def test_a_group_keeps_its_relations(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api, shop = two_backlogs(tmp_path, family())
    before = backlog_tasks(api)
    assert move(api, shop, TWO, ONE, ONE[:10]) == 0
    said = capsys.readouterr()
    assert said.out.count("would move") == 2
    assert said.out.endswith(f"closed/{ONE}.json\n(dry run: add --write)\n")
    assert said.err == ""
    assert (backlog_tasks(api), backlog_tasks(shop)) == (before, {})
    assert move(api, shop, TWO, ONE, "--write") == 0
    moved = backlog_tasks(shop)[f"open/{NEW_TWO}.json"]
    assert (moved["blocked_by"], moved["parent"], moved["related"]) == (
        [NEW_ONE],
        NEW_ONE,
        [NEW_ONE],
    )
    assert set(backlog_tasks(api)) == {
        f"closed/{ONE}.json",
        f"closed/{TWO}.json",
        f"open/{THREE}.json",
    }
    assert main(["doctor", str(api), str(shop)]) == 0


def test_one_refused_task_stops_the_group(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop = two_backlogs(tmp_path, [sample_task(1), sample_task(2, related=[THREE])])
    before = backlog_tasks(api)
    assert move(api, shop, ONE, TWO, "--write") == 2
    assert "t-00000002 has related" in capsys.readouterr().err
    assert move(api, shop, ONE, sample_id(9), "--write") == 2
    assert "no such task" in capsys.readouterr().err
    assert (backlog_tasks(api), backlog_tasks(shop)) == (before, {})


def test_relations_to_what_stays_are_left_out_when_asked(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    held = sample_task(2, related=[ONE, THREE], parent=THREE)
    api, shop = two_backlogs(tmp_path, [sample_task(1), held, sample_task(3)])
    assert move(api, shop, ONE, TWO, "--drop-relations", "--write") == 0
    moved = backlog_tasks(shop)[f"open/{NEW_TWO}.json"]
    assert (moved["related"], "parent" in moved) == ([NEW_ONE], False)
    record = backlog_tasks(api)[f"closed/{TWO}.json"]
    assert (record["related"], record["parent"]) == ([ONE, THREE], THREE)
    waits = sample_task(4, "blocked", blocked_by=[THREE])
    (api / ".tadu" / "open" / f"{sample_id(4)}.json").write_text(canonical_task_text(waits))
    capsys.readouterr()
    assert move(api, shop, sample_id(4), "--drop-relations", "--write") == 2
    assert "t-00000004: " in capsys.readouterr().err


def test_a_relation_to_a_task_moved_before_is_kept(tmp_path: Path) -> None:
    api, shop = two_backlogs(tmp_path, [sample_task(1), sample_task(2, related=[ONE])])
    assert move(api, shop, ONE, "--write") == 0
    assert move(api, shop, TWO, "--write") == 0
    assert backlog_tasks(shop)[f"open/{NEW_TWO}.json"]["related"] == [NEW_ONE]
    assert main(["doctor", str(api), str(shop)]) == 0


@pytest.mark.parametrize("stop", [0, 1, 2, 3])
def test_a_group_stopped_at_any_write_is_finished_by_a_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stop: int
) -> None:
    api, shop = two_backlogs(tmp_path, family())
    writes: list[object] = []

    def stopping(*args: object, write: bool, copy: object = None) -> str:
        if write:
            if len(writes) == stop:
                raise KeyboardInterrupt
            writes.append(args)
        return save_task(*args, write=write, copy=copy)  # type: ignore[arg-type]

    with monkeypatch.context() as patch:
        patch.setattr(tadu.save_moves, "save_task", stopping)
        with pytest.raises(KeyboardInterrupt):
            move(api, shop, ONE, TWO, "--write")
    assert move(api, shop, ONE, TWO, "--write") == 0
    assert set(backlog_tasks(shop)) == {f"open/{NEW_ONE}.json", f"open/{NEW_TWO}.json"}
    assert backlog_tasks(shop)[f"open/{NEW_TWO}.json"]["blocked_by"] == [NEW_ONE]
    assert main(["doctor", str(api), str(shop)]) == 0
