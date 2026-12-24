import pytest
from sample_task import sample_id, sample_task

from tadu.waiting_outcome import waiting_outcome

SHORT = {sample_id(n): f"t-0000000{n}" for n in (1, 2, 3)}
DONE = sample_task(1, "done")
REPLACED = sample_task(1, "cancelled", superseded_by=sample_id(3))
REVIEW = " waited on this task, which is cancelled, not done: review it"
RUN = "; if it can start, run tadu set t-00000002 state=pending --write"


@pytest.mark.parametrize(
    ("task", "closed", "still", "said"),
    [
        (sample_task(2, "blocked"), DONE, [], f": nothing blocks it now{RUN}"),
        (sample_task(2), DONE, [], ": nothing blocks it now"),
        (sample_task(2, "blocked"), DONE, [sample_id(3)], " still waits on t-00000003"),
        (
            sample_task(2, "blocked", blocker="Vendor."),
            DONE,
            [],
            ": no task blocks it any more, but it is still blocked by: Vendor.",
        ),
        (sample_task(2), sample_task(1, "cancelled"), [], REVIEW),
        (sample_task(2), REPLACED, [], f"{REVIEW} (block on t-00000003 instead?)"),
    ],
)
def test_what_is_said_of_a_task_that_waited(
    task: dict[str, object], closed: dict[str, object], still: list[str], said: str
) -> None:
    assert waiting_outcome(task, closed, still, SHORT) == said
