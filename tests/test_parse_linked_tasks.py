import pytest

from tadu.parse_linked_tasks import parse_linked_tasks
from tadu.source_link_error import SourceLinkError

ENTRY = {
    "repository": "shop",
    "task": "t-22222222-2222-4222-8222-222222222222",
    "mark": "urn:uuid:11111111-1111-4111-8111-111111111111",
}


def test_tasks_of_two_repositories() -> None:
    other = ENTRY | {"repository": "api", "mark": "urn:uuid:33333333-3333-4333-8333-333333333333"}
    tasks = parse_linked_tasks([ENTRY, other])
    assert [task.repository for task in tasks] == ["shop", "api"]


@pytest.mark.parametrize(
    ("entries", "reason"),
    [
        ([], "no tasks"),
        ({}, "no tasks"),
        ([ENTRY, ENTRY], "listed twice"),
        ([ENTRY, ENTRY | {"repository": "api"}], "same mark"),
    ],
)
def test_what_is_no_list(entries: object, reason: str) -> None:
    with pytest.raises(SourceLinkError, match=reason):
        parse_linked_tasks(entries)
