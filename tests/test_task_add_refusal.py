import argparse

from tadu.task_add_refusal import task_add_refusal


def test_no_id_is_refused_as_every_task_has_one() -> None:
    assert "every task" in str(task_add_refusal(argparse.Namespace(no_id=True)))
    assert task_add_refusal(argparse.Namespace(no_id=False)) is None
