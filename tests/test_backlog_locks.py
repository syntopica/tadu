from pathlib import Path

import pytest

import tadu.backlog_locks as module
from tadu.backlog_lock import backlog_lock


def test_both_roots_are_locked_in_one_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    one, other = tmp_path / "a", tmp_path / "b"
    one.mkdir()
    other.mkdir()
    taken: list[Path] = []

    def lock(root: Path) -> object:
        taken.append(root)
        return backlog_lock(root)

    monkeypatch.setattr(module, "backlog_lock", lock)
    with module.backlog_locks(one, other):
        pass
    with module.backlog_locks(other, one):
        pass
    assert set(taken[:2]) == {one, other}
    assert taken[2:] == taken[:2]
