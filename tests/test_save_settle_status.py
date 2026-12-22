import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from tadu.save_settle_status import save_settle_status
from tadu.settle_status import SettleStatus
from tadu.settle_status_path import settle_status_path

AT = datetime(2026, 12, 22, 14, tzinfo=timezone(timedelta(hours=2)))


def test_only_the_time_the_result_and_counts_in_utc(tmp_path: Path) -> None:
    save_settle_status(tmp_path, SettleStatus(AT, "failed", 0, 0))
    save_settle_status(tmp_path, SettleStatus(AT, "ran", 4, 2))
    path = settle_status_path(tmp_path)
    assert json.loads(path.read_text()) == {
        "version": 1,
        "at": "2026-12-22T12:00:00+00:00",
        "result": "ran",
        "links": 4,
        "person": 2,
    }
    assert list(path.parent.iterdir()) == [path]


def test_a_directory_that_cannot_be_written_is_said_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "file").write_text("")
    monkeypatch.setenv("TADU_STATE_DIR", str(tmp_path / "file"))
    save_settle_status(tmp_path, SettleStatus(AT, "ran", 0, 0))
    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith("tadu settle: the last result was not saved: ")


def test_a_replace_that_fails_leaves_no_temporary_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = settle_status_path(tmp_path)
    path.mkdir(parents=True)
    save_settle_status(tmp_path, SettleStatus(AT, "ran", 0, 0))
    assert list(path.parent.iterdir()) == [path]
    assert "was not saved" in capsys.readouterr().err
