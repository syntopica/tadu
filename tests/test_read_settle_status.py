import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from tadu.read_settle_status import read_settle_status
from tadu.settle_status import SettleStatus
from tadu.settle_status_path import settle_status_path

SAVED: dict[str, object] = {
    "version": 1,
    "at": "2026-12-22T12:00:00+00:00",
    "result": "ran",
    "links": 4,
    "person": 2,
}


def _write(workspace: Path, content: bytes) -> None:
    path = settle_status_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def test_what_was_saved(tmp_path: Path) -> None:
    assert read_settle_status(tmp_path) is None
    _write(tmp_path, json.dumps(SAVED).encode())
    at = datetime(2026, 12, 22, 12, tzinfo=UTC)
    assert read_settle_status(tmp_path) == SettleStatus(at, "ran", 4, 2)


@pytest.mark.parametrize(
    "broken",
    [
        {"version": 2},
        {"version": True},
        {"at": "2026-12-22T12:00:00"},
        {"at": "yesterday"},
        {"at": 1},
        {"result": "fine"},
        {"result": []},
        {"links": "4"},
        {"links": -1},
        {"person": True},
        {"person": None},
    ],
)
def test_a_wrong_value_reads_as_never_run(tmp_path: Path, broken: dict[str, object]) -> None:
    _write(tmp_path, json.dumps(SAVED | broken).encode())
    assert read_settle_status(tmp_path) is None


@pytest.mark.parametrize("content", [b"", b"{", b"[]", b"null", b"\xff", b"[" * 100_000, b"{}"])
def test_a_malformed_file_reads_as_never_run(tmp_path: Path, content: bytes) -> None:
    _write(tmp_path, content)
    assert read_settle_status(tmp_path) is None


def test_an_unreadable_file_reads_as_never_run(tmp_path: Path) -> None:
    settle_status_path(tmp_path).mkdir(parents=True)
    assert read_settle_status(tmp_path) is None
