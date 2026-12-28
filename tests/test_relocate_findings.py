from pathlib import Path

import pytest

from tadu.finding import Finding
from tadu.relocate_findings import relocate_findings


def test_paths_follow_the_root_as_typed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "sub").mkdir()
    found = (Finding("V001", "error", str(tmp_path.resolve() / "facts" / "x.json"), 0, "m"),)
    monkeypatch.chdir(tmp_path)
    assert Path(relocate_findings(found, Path())[0].path) == Path("facts/x.json")
    assert relocate_findings(found, tmp_path)[0].path == str(tmp_path / "facts" / "x.json")
    assert Path(relocate_findings(found, Path("sub"))[0].path) == Path("sub/../facts/x.json")
