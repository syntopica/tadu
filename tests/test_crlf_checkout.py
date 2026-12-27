"""Git for Windows checks files out with CRLF: that is not another layout of the task."""

from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_doctor_and_fmt_accept_crlf(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    task_backlog(tmp_path, [sample_task(1)])
    path = next((tmp_path / ".tadu/open").iterdir())
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    main(["doctor", str(tmp_path)])
    assert "J004" not in capsys.readouterr().out
    assert main(["fmt", str(tmp_path)]) == 0
    assert "would rewrite 0 files" in capsys.readouterr().out
