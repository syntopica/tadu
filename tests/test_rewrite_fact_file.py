from pathlib import Path

import pytest

from tadu.fact_write_error import FactWriteError
from tadu.rewrite_fact_file import rewrite_fact_file


def test_the_text_replaces_the_file(tmp_path: Path) -> None:
    path = tmp_path / "f.json"
    path.write_text("old")
    rewrite_fact_file(path, "new", "old")
    assert path.read_text() == "new"


def test_a_file_changed_meanwhile_is_left_alone(tmp_path: Path) -> None:
    path = tmp_path / "f.json"
    path.write_text("old")
    path.write_text("edited meanwhile")
    with pytest.raises(FactWriteError, match="changed while tadu worked"):
        rewrite_fact_file(path, "new", "old")
    assert path.read_text() == "edited meanwhile"
