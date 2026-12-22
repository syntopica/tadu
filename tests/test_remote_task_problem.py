from pathlib import Path

from tadu.linked_task import LinkedTask
from tadu.remote_task_problem import remote_task_problem
from tadu.task_file import TaskFile

ID = "t-00000001-0000-4000-8000-000000000000"
LINKED = LinkedTask("shop", ID, "urn:uuid:1")
TASK: dict[str, object] = {"tadu": 2, "id": ID, "title": "Quote", "state": "pending"}
TASK |= {"category": "shop", "type": "bug", "priority": "normal", "links": ["urn:uuid:1"]}


def problem(changes: dict[str, object]) -> str | None:
    file = TaskFile(Path(f"open/{ID}.json"), "", TASK | changes, writable=True)
    return remote_task_problem(file, LINKED)


def test_a_marked_task_in_place_is_believed() -> None:
    assert problem({}) is None


def test_the_reasons_not_to() -> None:
    assert problem({"links": ["urn:uuid:2"]}) == "it does not carry the link's mark"
    assert problem({"priority": "top"}) is not None
