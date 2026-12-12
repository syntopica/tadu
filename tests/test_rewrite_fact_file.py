from pathlib import Path

import pytest

from tadu.fact_write_error import FactWriteError
from tadu.rewrite_fact_file import rewrite_fact_file


def test_the_text_replaces_the_file(tmp_path: Path) -> None:
    path = tmp_path / "f.json"
    path.write_text("old")
    rewrite_fact_file(path, "new")
    assert path.read_text() == "new"


def test_a_file_changed_meanwhile_is_left_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "f.json"
    path.write_text("old")
    monkeypatch.setattr("tadu.rewrite_fact_file.backlog_unchanged", lambda *_: False)
    with pytest.raises(FactWriteError, match="changed while tadu worked"):
        rewrite_fact_file(path, "new")
    assert path.read_text() == "old"
