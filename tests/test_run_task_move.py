"""A task moves to another backlog with a new id, and its old file says where it went."""

from pathlib import Path

import pytest
from local_today import local_today
from sample_task import sample_id, sample_task
from two_backlogs import backlog_tasks, two_backlogs

from tadu.cli import main
from tadu.stable_task_id import stable_task_id

ID = sample_id(1)
NEW = stable_task_id("move", ID)


def move(api: Path, shop: Path, *options: str) -> int:
    return main(["move", ID[:10], "--root", str(api), "--to", str(shop), *options])


def test_a_move_writes_there_and_closes_here(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    held = {"notes": ["Old note."], "started": "2026-10-30", "due": "2026-12-01"}
    task = sample_task(1, "in_progress", assignees=["ana"], **held)
    api, shop = two_backlogs(tmp_path, [task])
    before = backlog_tasks(api)
    assert move(api, shop) == 0
    there = shop / ".tadu" / "open" / f"{NEW}.json"
    assert capsys.readouterr().out == (
        f"tadu move: would move {ID[:10]} -> {there}\n"
        f"  closed here: .tadu/closed/{ID}.json\n(dry run: add --write)\n"
    )
    assert (backlog_tasks(api), backlog_tasks(shop)) == (before, {})
    assert move(api, shop, "--write") == 0
    assert capsys.readouterr().out.startswith(f"tadu move: moved {ID[:10]} -> {there}\n")
    assert backlog_tasks(shop) == {f"open/{NEW}.json": {**task, "id": NEW}}
    assert backlog_tasks(api) == {
        f"closed/{ID}.json": {
            **task,
            "state": "cancelled",
            "closed": str(local_today()),
            "resolution": "Moved to another repository.",
            "moved_to": {"task": NEW},
        }
    }
    assert main(["doctor", str(api), str(shop)]) == 0


def test_a_label_and_the_names_of_the_other_backlog(tmp_path: Path) -> None:
    config: dict[str, object] = {
        "tadu": 2,
        "categories": {"orders": "Orders"},
        "types": {"bug": "Bug"},
        "milestones": {"v9": {"title": "Nine"}},
    }
    api, shop = two_backlogs(tmp_path, [sample_task(1, milestone="v1")], config)
    given = ["--category", "orders", "--type", "bug", "--milestone", "", "--label", "shop"]
    assert move(api, shop, *given, "--write") == 0
    moved = backlog_tasks(shop)[f"open/{NEW}.json"]
    assert (moved["category"], moved["type"], "milestone" in moved) == ("orders", "bug", False)
    record = backlog_tasks(api)[f"closed/{ID}.json"]
    assert (record["resolution"], record["moved_to"]) == (
        "Moved to shop.",
        {"task": NEW, "repository": "shop"},
    )
    assert (record["category"], record["milestone"]) == ("core", "v1")


def test_a_name_the_other_backlog_does_not_declare_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config: dict[str, object] = {"tadu": 2, "categories": {"ops": "O", "orders": "O"}}
    config["milestones"] = {}
    api, shop = two_backlogs(tmp_path, [sample_task(1, milestone="v1")], config)
    assert move(api, shop, "--write") == 2
    said = capsys.readouterr().err
    assert "category core is not declared there; give --category: general, ops, orders" in said
    assert "milestone v1 is not declared there; give --milestone ('' leaves it out): none" in said
    assert backlog_tasks(shop) == {}


@pytest.mark.parametrize(
    ("own", "other", "why"),
    [
        ({"blocked_by": [sample_id(2)]}, {}, "has blocked_by t-00000002: a relation cannot leave"),
        ({"related": [sample_id(2)]}, {}, "has related t-00000002: a relation cannot leave"),
        ({}, {"blocked_by": [ID]}, "open tasks name t-00000001: t-00000002 (blocked_by); change"),
        ({}, {"parent": ID}, "open tasks name t-00000001: t-00000002 (parent); change"),
        ({"links": [f"urn:uuid:{sample_id(2)[2:]}"]}, {}, "is linked to an adopted source"),
        ({"state": "done", "closed": "2026-11-01", "result": "R.", "evidence": ["e"]}, {}, "done"),
    ],
)
def test_a_task_tied_to_its_repository_is_refused(  # noqa: PLR0913, PLR0917 - both tasks and the message vary
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    own: dict[str, object],
    other: dict[str, object],
    why: str,
) -> None:
    api, shop = two_backlogs(tmp_path, [sample_task(1) | own, sample_task(2) | other])
    before = backlog_tasks(api)
    assert move(api, shop, "--write") == 2
    assert why in capsys.readouterr().err
    assert (backlog_tasks(api), backlog_tasks(shop)) == (before, {})


def test_a_task_that_only_mentions_it_does_not_hold_it(tmp_path: Path) -> None:
    api, shop = two_backlogs(tmp_path, [sample_task(1), sample_task(2, related=[ID])])
    assert move(api, shop, "--write") == 0


def test_what_is_no_second_backlog_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop = two_backlogs(tmp_path)
    (tmp_path / "link").symlink_to(api)
    assert move(api, tmp_path / "link", "--write") == 2
    assert "is the backlog the task is already in" in capsys.readouterr().err
    assert move(api, tmp_path, "--write") == 2
    assert "no .tadu/tadu.json" in capsys.readouterr().err
    assert move(api, shop, "--label", "a\nb", "--write") == 2
    assert "moved_to must hold task" in capsys.readouterr().err
    assert backlog_tasks(shop) == {}


def test_a_moved_task_says_where_it_is(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api, shop = two_backlogs(tmp_path)
    assert move(api, shop, "--label", "shop", "--write") == 0
    capsys.readouterr()
    said = f"{ID[:10]} was moved to {NEW} in shop; work on it there\n"
    root = ["--root", str(api)]
    for command in (
        ["move", ID, "--to", str(shop), *root],
        ["reopen", ID, "--reason", "Why.", *root],
        ["claim", ID, "--as", "ana", *root],
    ):
        assert main(command) == 2
        assert capsys.readouterr().err == f"tadu {command[0]}: {said}"
    assert main(["set", ID, "moved_to=x", *root]) == 2


def test_doctor_names_where_a_blocker_went(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gone = sample_task(1, "cancelled", moved_to={"task": NEW})
    waits = sample_task(2, "blocked", blocked_by=[ID])
    api, _ = two_backlogs(tmp_path, [gone, waits])
    assert main(["doctor", str(api), "--json"]) == 0
    said = f"it was moved to {NEW} in another repository, say in blocker"
    assert said in capsys.readouterr().out
