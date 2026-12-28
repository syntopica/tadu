import os
import stat
import sys
from pathlib import Path

import pytest

from tadu.create_file_exclusively import create_file_exclusively
from tadu.sync_directory import sync_directory
from tadu.write_file_atomically import write_file_atomically


@pytest.fixture
def flushed(monkeypatch: pytest.MonkeyPatch) -> list[bool]:
    """Whether each fsync was of a directory, in order."""
    kinds: list[bool] = []
    monkeypatch.setattr(os, "fsync", lambda fd: kinds.append(stat.S_ISDIR(os.fstat(fd).st_mode)))
    return kinds


@pytest.mark.skipif(sys.platform == "win32", reason="Windows flushes no directory")
def test_a_new_name_is_flushed_after_the_file(tmp_path: Path, flushed: list[bool]) -> None:
    write_file_atomically(tmp_path / "a", "a")
    create_file_exclusively(tmp_path / "b", "b")
    assert flushed == [False, True, False, True]


def test_a_directory_that_cannot_be_flushed_is_let_be(
    tmp_path: Path, flushed: list[bool], monkeypatch: pytest.MonkeyPatch
) -> None:
    sync_directory(tmp_path / "missing")
    monkeypatch.setattr(sys, "platform", "win32")
    sync_directory(tmp_path)
    assert flushed == []
