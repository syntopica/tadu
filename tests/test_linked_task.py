from dataclasses import FrozenInstanceError

import pytest

from tadu.linked_task import LinkedTask


def test_a_linked_task_cannot_be_changed() -> None:
    linked = LinkedTask("shop", "t-1", "urn:uuid:1")
    with pytest.raises(FrozenInstanceError):
        linked.mark = "urn:uuid:2"  # type: ignore[misc]
