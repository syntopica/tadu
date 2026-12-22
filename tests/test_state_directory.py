from pathlib import Path

import pytest

import tadu.state_directory
from tadu.state_directory import state_directory


def test_the_variable_else_the_users_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("TADU_STATE_DIR", str(tmp_path))
    assert state_directory() == tmp_path
    monkeypatch.delenv("TADU_STATE_DIR")
    monkeypatch.setattr(tadu.state_directory, "user_state_dir", lambda *_, **__: "/s/tadu")
    assert state_directory() == Path("/s/tadu")
