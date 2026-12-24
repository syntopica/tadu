from pathlib import Path

import pytest
from coverage import Coverage
from coverage_paused import coverage_paused


def during() -> str:
    return "inside the block"


def after() -> str:
    return "after the block"


def test_only_what_runs_after_the_block_is_measured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outer = Coverage.current()
    own = Coverage(data_file=str(tmp_path / "data"), include=[__file__], config_file=False)
    monkeypatch.setattr(Coverage, "current", lambda: own)
    if outer:
        outer.stop()
    own.start()
    try:
        with coverage_paused():
            during()
        after()
    finally:
        own.stop()
        if outer:
            outer.start()
    lines = own.get_data().lines(__file__) or []
    assert during.__code__.co_firstlineno + 1 not in lines
    assert after.__code__.co_firstlineno + 1 in lines


def test_nothing_happens_without_coverage(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Coverage, "current", lambda: None)
    with coverage_paused():
        assert during()
