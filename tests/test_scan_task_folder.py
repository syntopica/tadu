from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.scan_task_folder import scan_task_folder


@pytest.mark.parametrize("target", ["nowhere.json", "broken.json"], ids=["to nothing", "to itself"])
def test_a_broken_link_is_reported_and_stops_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], target: str
) -> None:
    repo = task_backlog(tmp_path, [sample_task(1)])
    folder = repo / ".tadu/open"
    (folder / "broken.json").symlink_to(target)
    (folder / "2026").mkdir()
    (folder / "2026/notes.txt").touch()
    assert sorted(scan_task_folder(folder)) == ["broken.json", f"{sample_id(1)}.json"]
    assert main(["list", str(repo)]) == 0
    assert "Task 1" in capsys.readouterr().out
    assert main(["doctor", str(repo)]) == 1
    assert "broken.json:0: error J001" in capsys.readouterr().out


def test_a_folder_that_is_missing(tmp_path: Path) -> None:
    assert scan_task_folder(tmp_path / "gone") == {}


def test_a_file_moved_meanwhile_is_left_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "gone.json").touch()
    monkeypatch.setattr("tadu.scan_task_folder.entry_status", lambda _: None)
    assert scan_task_folder(tmp_path) == {}


def test_a_folder_reached_through_a_link_is_not_entered(tmp_path: Path) -> None:
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "t-1.json").touch()
    (tmp_path / "open").mkdir()
    (tmp_path / "open" / "linked").symlink_to(tmp_path / "outside")
    assert scan_task_folder(tmp_path / "open") == {}
