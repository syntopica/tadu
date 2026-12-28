import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from with_slashes import with_slashes

from tadu.cli import main


@pytest.mark.parametrize("folder", ["open", "archive/2026"])
@pytest.mark.parametrize("markdown", [True, False])
def test_task_files_without_a_config_are_checked_and_the_config_is_missed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], folder: str, *, markdown: bool
) -> None:
    if markdown:
        (tmp_path / "TODO.md").write_text("# TODO\n")
        (tmp_path / "TODO_LOG.md").write_text("# Log\n")
    state = "pending" if folder == "open" else "done"
    path = tmp_path / ".tadu" / folder / f"{sample_id(1)}.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(sample_task(1, state, priority="soon")))
    assert main(["doctor", str(tmp_path)]) == 1
    out = with_slashes(capsys.readouterr().out)
    assert ".tadu/tadu.json:0: error C001 missing; restore it from git" in out
    assert "J003" in out
    assert "T001" not in out


def test_another_todo_folder_is_not_a_backlog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n")
    path = tmp_path / ".tadu" / "open" / "notes.json"
    path.parent.mkdir(parents=True)
    path.write_text("{}")
    main(["doctor", str(tmp_path)])
    assert "C001" not in capsys.readouterr().out
