from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.load_task_files import load_task_files
from tadu.raise_unless_missing import raise_unless_missing
from tadu.task_file_paths import task_file_paths
from tadu.unreadable_file_error import UnreadableFileError


def test_only_a_missing_folder_is_an_empty_one(tmp_path: Path) -> None:
    raise_unless_missing(FileNotFoundError(2, "No such file or directory", str(tmp_path)))
    assert task_file_paths(tmp_path / "gone") == []
    with pytest.raises(UnreadableFileError) as caught:
        raise_unless_missing(PermissionError(13, "Permission denied", str(tmp_path / "open")))
    assert (caught.value.path, caught.value.reason) == (tmp_path / "open", "Permission denied")


def test_a_folder_that_cannot_be_listed_is_a_problem_beside_the_files_read(tmp_path: Path) -> None:
    todo = task_backlog(tmp_path, [sample_task(1)]) / ".tadu"
    (todo / "closed").symlink_to(todo / "closed")  # a link to itself: no user can list it
    files, problems = load_task_files(todo)
    assert len(files) == 1
    assert [path for path, _ in problems] == [todo / "closed"]
