import os
import sys
from pathlib import Path

import pytest

from tadu.flush_folder import flush_folder


def test_windows_flushes_each_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "open").mkdir()
    for name in ("tadu.json", "open/t-1.json"):
        (tmp_path / name).write_text("{}")
    flushed: list[int] = []
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(os, "fsync", flushed.append)
    monkeypatch.delattr(os, "sync", raising=False)
    flush_folder(tmp_path)
    assert len(flushed) == 2
    assert (tmp_path / "open/t-1.json").read_text() == "{}"
