from pathlib import Path

from git_repo import commit, git_repo

from tadu.linked_task import LinkedTask
from tadu.remote_task_at import remote_task_at
from tadu.remote_tip import RemoteTip


def test_a_path_git_cannot_give_is_unreadable(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    tip = RemoteTip(root, "main", commit(root, {"a": "a\n"}, "one"), "")
    found = remote_task_at(tip, ".tadu//closed/t.json", LinkedTask("shop", "t", "urn:uuid:1"))
    assert found.state == "unreadable"
    assert ".tadu/closed/t.json: not JSON" in (found.reason or "")
