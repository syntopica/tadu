import json
from pathlib import Path

import pytest
from git_repo import commit, git_repo

from tadu.history_error import HistoryError
from tadu.remote_task_files import remote_task_files
from tadu.remote_tip import RemoteTip

ID = "t-00000001-0000-4000-8000-000000000000"
CONFIG = json.dumps({"tadu": 2, "categories": {"shop": "Shop"}})


def test_every_file_of_an_id(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    files = {
        "apps/api/.tadu/tadu.json": CONFIG,
        f"apps/api/.tadu/open/{ID}.json": "{}",
        f"apps/api/.tadu/archive/2025/03/{ID}.json": "{}",
        "apps/api/.tadu/open/notes.md": "x",
        f".tadu/open/{ID}.json": "{}",
    }
    tip = RemoteTip(root, "main", commit(root, files, "one"), "apps/")
    folder = "apps/api/.tadu"
    assert remote_task_files(tip, "api") == {
        ID: (f"{folder}//archive/2025/03/{ID}.json", f"{folder}//open/{ID}.json")
    }


@pytest.mark.parametrize("config", [None, "{", "[]", '{"tadu": 1, "categories": {"shop": "Shop"}}'])
def test_no_valid_format_2_backlog(tmp_path: Path, config: str | None) -> None:
    root = git_repo(tmp_path)
    files = {f".tadu/open/{ID}.json": "{}"} | ({".tadu/tadu.json": config} if config else {})
    tip = RemoteTip(root, "main", commit(root, files, "one"), "")
    with pytest.raises(HistoryError, match=r".tadu/tadu\.json"):
        remote_task_files(tip, ".")
