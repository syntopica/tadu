from sample_task import sample_task

from tadu.reopened_task import reopened_task
from tadu.stopped_reopen_reason import stopped_reopen_reason

DONE = sample_task(1, "done")


def test_the_reason_of_the_last_reopen_or_none() -> None:
    first = reopened_task(DONE, "First.", "2026-11-02")
    assert stopped_reopen_reason(first, DONE) == "First."
    again = {**first, "state": "done", "closed": "2026-11-03", "result": "R", "evidence": ["e"]}
    assert stopped_reopen_reason(reopened_task(again, "Second.", "2026-11-04"), again) == "Second."
    assert stopped_reopen_reason({**first, "priority": "low"}, DONE) is None
    assert stopped_reopen_reason(sample_task(1), DONE) is None
    assert stopped_reopen_reason(first, sample_task(1)) is None
