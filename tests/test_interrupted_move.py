"""A move stopped between its writes is finished by a retry, unless a copy changed since."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from two_backlogs import backlog_tasks, two_backlogs

from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main
from tadu.moved_away_task import moved_away_task
from tadu.stable_task_id import stable_task_id

ID = sample_id(1)
NEW = stable_task_id("move", ID)


def stopped(tmp_path: Path, *, closed: bool) -> tuple[Path, Path, list[str]]:
    """Both backlogs after the first write, or also after the second; the command to retry."""
    api, shop = two_backlogs(tmp_path)
    folder = shop / ".tadu" / "open"
    folder.mkdir()
    (folder / f"{NEW}.json").write_text(canonical_task_text({**sample_task(1), "id": NEW}))
    if closed:
        record = moved_away_task(sample_task(1), NEW, "shop", "2026-11-02")
        (api / ".tadu" / "closed").mkdir()
        (api / ".tadu" / "closed" / f"{ID}.json").write_text(canonical_task_text(record))
    return api, shop, ["move", ID, "--root", str(api), "--to", str(shop)]


def change(path: Path, **changed: object) -> None:
    path.write_text(canonical_task_text(json.loads(path.read_text()) | changed))


@pytest.mark.parametrize("closed", [False, True])
def test_a_retry_finishes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], *, closed: bool
) -> None:
    api, shop, again = stopped(tmp_path, closed=closed)
    before = backlog_tasks(shop)
    assert main(again) == 0
    assert "would finish the stopped move of t-00000001" in capsys.readouterr().out
    assert main([*again, "--write"]) == 0
    assert "tadu move: finished the stopped move of t-00000001" in capsys.readouterr().out
    assert backlog_tasks(shop) == before
    assert list(backlog_tasks(api)) == [f"closed/{ID}.json"]
    assert backlog_tasks(api)[f"closed/{ID}.json"]["moved_to"] == (
        {"task": NEW, "repository": "shop"} if closed else {"task": NEW}
    )
    assert main(["doctor", str(api), str(shop)]) == 0


def test_every_command_names_the_move(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api, _, _ = stopped(tmp_path, closed=True)
    advice = "run tadu move t-00000001 --to <the same repository> again to finish it"
    assert main(["doctor", str(api)]) == 1
    assert advice in capsys.readouterr().out
    for command in (
        ["close", str(api), "--id", ID, "--evidence", "e", "--write"],
        ["close", str(api), "--id", ID, "--resolution", "Moved to shop.", "--write"],
        ["set", ID, "priority=high", "--root", str(api), "--write"],
        ["reopen", ID, "--reason", "Why.", "--root", str(api), "--write"],
    ):
        assert main(command) == 2
        assert advice in capsys.readouterr().err


def test_a_copy_changed_since_is_not_overwritten(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop, again = stopped(tmp_path, closed=False)
    change(shop / ".tadu" / "open" / f"{NEW}.json", priority="high")
    before = backlog_tasks(api)
    assert main([*again, "--write"]) == 2
    assert "it differs from the open task" in capsys.readouterr().err
    assert backlog_tasks(api) == before


def test_an_open_copy_changed_since_it_was_closed_is_not_deleted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop, again = stopped(tmp_path, closed=True)
    # the moved task may go on: only the copy to delete must be what was closed
    change(shop / ".tadu" / "open" / f"{NEW}.json", priority="low")
    assert main(again) == 0
    capsys.readouterr()
    change(api / ".tadu" / "open" / f"{ID}.json", priority="high")
    assert main([*again, "--write"]) == 2
    assert "differs from it in priority" in capsys.readouterr().err
    assert (api / ".tadu" / "open" / f"{ID}.json").exists()


def test_the_wrong_repository_finishes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, shop, again = stopped(tmp_path, closed=True)
    (shop / ".tadu" / "open" / f"{NEW}.json").unlink()
    assert main([*again, "--write"]) == 2
    assert f"{NEW} is not in --to; give its repository" in capsys.readouterr().err
    assert (api / ".tadu" / "open" / f"{ID}.json").exists()


def test_an_open_copy_left_by_a_stopped_close_is_not_a_move(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, _, again = stopped(tmp_path, closed=True)
    done = canonical_task_text(sample_task(1, "done"))
    (api / ".tadu" / "closed" / f"{ID}.json").write_text(done)
    assert main([*again, "--write"]) == 2
    assert "run tadu close --id t-00000001 again" in capsys.readouterr().err


def test_evidence_added_to_the_open_copy_since_is_not_lost(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api, _, again = stopped(tmp_path, closed=True)
    change(api / ".tadu" / "open" / f"{ID}.json", evidence=["Checked by hand."])
    before = backlog_tasks(api)
    assert main([*again, "--write"]) == 2
    assert "differs from it in evidence" in capsys.readouterr().err
    assert backlog_tasks(api) == before
