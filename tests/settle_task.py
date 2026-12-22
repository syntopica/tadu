"""A task and the link entry that names it, for a test of `tadu settle`."""

from sample_task import sample_task

from tadu.linked_task import LinkedTask


def settle_task(
    number: int, repository: str = "shop", state: str = "done"
) -> tuple[dict[str, object], LinkedTask]:
    """Task `number` in `state`, carrying its mark."""
    mark = f"urn:uuid:{number:08x}-1111-4111-8111-111111111111"
    task = sample_task(number, state, links=[mark])
    return task, LinkedTask(repository, str(task["id"]), mark)
