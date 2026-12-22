from dataclasses import replace

import pytest
from sample_link import LINK

from tadu.adopted_link import adopted_link
from tadu.linked_task import LinkedTask
from tadu.source_link_error import SourceLinkError

HELD = LINK.tasks[0]
OTHER = LinkedTask("blog", HELD.task, "urn:uuid:22222222-2222-4222-8222-222222222222")


def test_a_new_link() -> None:
    link = adopted_link((replace(LINK, released="2025-03-04"),), "mail:a", "r2", OTHER)
    assert link.name != LINK.name
    assert link.name.endswith(".json")
    assert (link.source, link.revision, link.tasks, link.released) == (
        "mail:a",
        "r2",
        (OTHER,),
        None,
    )


def test_a_task_is_added_and_a_held_one_keeps_its_place() -> None:
    two = adopted_link((LINK,), "mail:a", "r2", OTHER)
    assert (two.name, two.revision, two.tasks) == (LINK.name, "r2", (HELD, OTHER))
    assert adopted_link((two,), "mail:a", "r2", HELD) == two
    marked = replace(HELD, mark=OTHER.mark)
    assert adopted_link((two,), "mail:a", "r2", marked).tasks == (marked, OTHER)


def test_two_active_links() -> None:
    with pytest.raises(SourceLinkError):
        adopted_link((LINK, replace(LINK, name="b.json")), "mail:a", "r2", OTHER)
