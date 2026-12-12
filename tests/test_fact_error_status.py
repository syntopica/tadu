from pathlib import Path

import pytest

from tadu.fact_error_status import fact_error_status
from tadu.fact_usage_error import FactUsageError
from tadu.fact_write_error import FactWriteError
from tadu.unreadable_file_error import UnreadableFileError


def test_statuses(capsys: pytest.CaptureFixture[str]) -> None:
    assert fact_error_status("set", FactWriteError(("a: x", "b: y"))) == 1
    assert capsys.readouterr().err == "tadu fact set: a: x\ntadu fact set: b: y\n"
    assert fact_error_status("set", UnreadableFileError(Path("f"), "gone")) == 1
    assert "could not be read" in capsys.readouterr().err
    assert fact_error_status("set", FactUsageError("bad")) == 2
    assert capsys.readouterr().err == "tadu fact set: bad\n"
    assert fact_error_status("init", FileExistsError(17, "exists", "m.json")) == 2
    assert capsys.readouterr().err == "tadu fact init: m.json already exists\n"
