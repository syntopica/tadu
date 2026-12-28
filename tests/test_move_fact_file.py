from pathlib import Path

import pytest
from needs_permission_bits import needs_permission_bits

import tadu.move_fact_file
from tadu.create_file_exclusively import create_file_exclusively
from tadu.fact_write_error import FactWriteError
from tadu.move_fact_file import move_fact_file


def test_the_old_file_goes_once_the_new_one_exists(tmp_path: Path) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text("claimed")
    move_fact_file(old, "claimed", new, "verified")
    assert (old.exists(), new.read_text()) == (False, "verified")


def test_an_edit_made_before_writes_nothing(tmp_path: Path) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text("edited")
    with pytest.raises(FactWriteError, match="nothing written, run again"):
        move_fact_file(old, "claimed", new, "verified")
    assert (old.read_text(), new.exists()) == ("edited", False)


def test_an_edit_made_during_the_write_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text("claimed")

    def edited_meanwhile(target: Path, text: str, *, mode: int | None = None) -> None:
        create_file_exclusively(target, text, mode=mode)
        old.write_text("edited")

    monkeypatch.setattr(tadu.move_fact_file, "create_file_exclusively", edited_meanwhile)
    with pytest.raises(FactWriteError, match="both are kept, merge them by hand"):
        move_fact_file(old, "claimed", new, "verified")
    assert (old.read_text(), new.read_text()) == ("edited", "verified")


@needs_permission_bits
def test_the_moved_file_keeps_its_mode(tmp_path: Path) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text("claimed")
    old.chmod(0o600)
    move_fact_file(old, "claimed", new, "verified")
    assert new.stat().st_mode & 0o777 == 0o600
