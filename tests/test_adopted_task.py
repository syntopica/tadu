from argparse import Namespace
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from sample_link import LINK
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.adopted_task import adopted_task
from tadu.linked_task import LinkedTask
from tadu.task_command_error import TaskCommandError

MARK = "urn:uuid:33333333-3333-4333-8333-333333333333"
ARGS = Namespace(repository="shop", task=sample_id(1))
TODAY = date(2025, 3, 4)


def todo(tmp_path: Path, links: object) -> Path:
    return task_backlog(tmp_path, [sample_task(1, links=links)]) / ".tadu"


def test_the_marks_of_the_link_and_the_task(tmp_path: Path) -> None:
    link = replace(LINK, tasks=(LinkedTask("shop", sample_id(1), MARK),))
    folder = todo(tmp_path, links=[MARK])
    task, old, mark = adopted_task(ARGS, TODAY, folder, link)
    assert (mark, task["links"]) == (MARK, [MARK])
    assert old is not None
    task, _, mark = adopted_task(ARGS, TODAY, folder, None)
    assert mark != MARK
    assert task["links"] == [MARK, mark]


def test_links_that_are_not_a_list_are_not_overwritten(tmp_path: Path) -> None:
    with pytest.raises(TaskCommandError, match="not an open and valid task"):
        adopted_task(ARGS, TODAY, todo(tmp_path, links="https://example.com"), None)
