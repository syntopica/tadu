import pytest

from tadu.linked_task import LinkedTask
from tadu.parse_linked_task import parse_linked_task
from tadu.source_link_error import SourceLinkError

TASK = "t-22222222-2222-4222-8222-222222222222"
MARK = "urn:uuid:11111111-1111-4111-8111-111111111111"
ENTRY: dict[str, object] = {"repository": "shop", "task": TASK, "mark": MARK}


def test_one_entry() -> None:
    assert parse_linked_task(ENTRY) == LinkedTask("shop", TASK, MARK)


@pytest.mark.parametrize(
    "entry",
    [
        "shop",
        {"repository": "shop", "task": TASK},
        ENTRY | {"extra": 1},
        ENTRY | {"repository": ""},
        ENTRY | {"repository": 1},
        ENTRY | {"task": "t-1"},
        ENTRY | {"task": f"{TASK}\n"},
        ENTRY | {"task": None},
        ENTRY | {"mark": "https://example.com"},
        ENTRY | {"mark": None},
    ],
)
def test_what_is_no_entry(entry: object) -> None:
    with pytest.raises(SourceLinkError):
        parse_linked_task(entry)
