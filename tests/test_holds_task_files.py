from pathlib import Path

import pytest

from tadu.holds_task_files import holds_task_files


@pytest.mark.parametrize("folder", ["open", "closed", "archive/2025/03"])
def test_a_task_file_in_any_folder(tmp_path: Path, folder: str) -> None:
    assert not holds_task_files(tmp_path)
    (tmp_path / folder).mkdir(parents=True)
    (tmp_path / folder / "notes.json").write_text("{}")
    assert not holds_task_files(tmp_path)
    (tmp_path / folder / "t-1.json").write_text("{}")
    assert holds_task_files(tmp_path)
