import hashlib
import os
from pathlib import Path

import pytest

from tadu.settle_status_path import settle_status_path


def test_one_file_per_resolved_workspace(
    tmp_path: Path, private_state_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    name = hashlib.sha256(os.fsencode(tmp_path.resolve())).hexdigest()
    assert settle_status_path(Path()) == private_state_dir / "settle" / f"{name}.json"
    assert settle_status_path(tmp_path) == settle_status_path(Path())
    assert settle_status_path(tmp_path / "other") != settle_status_path(tmp_path)
