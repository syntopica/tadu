from argparse import Namespace
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from source_workspace import source_workspace

from tadu.fetched_workspace import fetched_workspace
from tadu.load_local_config import load_local_config
from tadu.refuse_closed_on_remote import refuse_closed_on_remote
from tadu.task_command_error import TaskCommandError


@pytest.mark.parametrize("state", ["open", "done", "cancelled"])
def test_only_a_closed_task_is_refused(tmp_path: Path, state: str) -> None:
    work = source_workspace(tmp_path, {})
    work.push_task("shop", sample_task(1, state))
    workspace = fetched_workspace(work.root)[0]
    local = load_local_config(work.root, workspace)
    args = Namespace(task="t-1", repository="shop")
    refuse_closed_on_remote(args, workspace, local, sample_id(9))
    refuse_closed_on_remote(Namespace(task=None), workspace, local, sample_id(1))
    if state == "open":
        refuse_closed_on_remote(args, workspace, local, sample_id(1))
        return
    with pytest.raises(TaskCommandError, match=f"is {state} on the remote of shop"):
        refuse_closed_on_remote(args, workspace, local, sample_id(1))
