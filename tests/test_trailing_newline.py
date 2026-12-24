"""No stored id, slug, actor or link may end in a newline: Python's `$` would let it through."""

import re

import pytest
from sample_task import sample_id, sample_task

from tadu.actor_pattern import ACTOR_PATTERN
from tadu.fact_id_pattern import FACT_ID_PATTERN
from tadu.label_pattern import LABEL_PATTERN
from tadu.task_id_pattern import TASK_ID_PATTERN
from tadu.task_problems import task_problems
from tadu.uri_pattern import URI_PATTERN

VALUES: dict[str, str | list[str]] = {
    "id": sample_id(1),
    "category": "tests",
    "type": "bug",
    "milestone": "v1",
    "created_by": "agent:scout",
    "assignees": ["ana"],
    "labels": ["ui"],
    "links": ["https://example.com/a"],
    "blocked_by": [sample_id(2)],
    "related": [sample_id(2)],
    "parent": sample_id(2),
}


@pytest.mark.parametrize("key", VALUES)
def test_a_task_value_with_a_final_newline_is_a_problem(key: str) -> None:
    good = VALUES[key]
    bad = [f"{good[0]}\n"] if isinstance(good, list) else f"{good}\n"
    assert task_problems({**sample_task(1), key: good}) == ()
    assert any(key in problem for problem in task_problems({**sample_task(1), key: bad}))


@pytest.mark.parametrize(
    ("pattern", "text"),
    [
        (TASK_ID_PATTERN, sample_id(1)),
        (FACT_ID_PATTERN, "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01"),
        (LABEL_PATTERN, "ui"),
        (ACTOR_PATTERN, "agent:scout"),
        (URI_PATTERN, "mail:a"),
    ],
)
def test_a_pattern_stops_at_the_end_of_the_text(pattern: re.Pattern[str], text: str) -> None:
    assert pattern.match(text)
    assert not pattern.match(f"{text}\n")
