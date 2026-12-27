from pathlib import Path

from tadu.task_folder_files import task_folder_files


def test_only_the_folders_that_hold_tasks_are_searched(tmp_path: Path) -> None:
    names = ["open/t-1.json", "closed/t-1.json", "archive/2025/t-1.json"]
    for name in [*names, "backup/t-1.json", "t-1.json", "open/t-2.json"]:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("{}")
    assert task_folder_files(tmp_path, "t-1") == [tmp_path / name for name in names]
    assert len(task_folder_files(tmp_path, "*")) == 4
