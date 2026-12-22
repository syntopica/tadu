from dataclasses import FrozenInstanceError

import pytest

from tadu.remote_task import RemoteTask


def test_a_remote_task_cannot_be_changed() -> None:
    task = RemoteTask("open", None)
    with pytest.raises(FrozenInstanceError):
        task.state = "done"  # type: ignore[misc]
