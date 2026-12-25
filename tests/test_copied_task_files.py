import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.copied_task_files import copied_task_files

CONFIG: dict[str, object] = {
    "tadu": 2,
    "categories": {"core": "Core"},
    "archive": {"after_days": 1},
}


@pytest.mark.parametrize("other", ["archive/2026", "archive/2025", "open"])
def test_a_task_with_another_copy_is_not_archived(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], other: str
) -> None:
    alone, copied = sample_task(1, "done"), sample_task(2, "done")
    todo = task_backlog(tmp_path, [alone, copied], CONFIG) / ".tadu"
    name = f"{sample_id(2)}.json"
    (todo / other).mkdir(parents=True, exist_ok=True)
    text = json.dumps({**copied, "evidence": ["another proof"]})
    (todo / other / name).write_text(text)
    assert copied_task_files(todo) == {name}
    assert main(["archive", str(tmp_path), "--write"]) == 0
    shown = capsys.readouterr()
    assert shown.out.endswith("tadu archive: 1 move\n")
    assert shown.err == (
        f"tadu archive: {name}: in several folders (doctor's J007); left where it is\n"
    )
    assert (todo / other / name).read_text() == text
    assert "pytest passes" in (todo / "closed" / name).read_text()
    assert (todo / "archive/2026" / f"{sample_id(1)}.json").is_file()
