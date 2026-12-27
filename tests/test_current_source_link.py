from dataclasses import replace
from pathlib import Path

import pytest
from sample_link import LINK

from tadu.current_source_link import current_source_link
from tadu.link_move import LinkMove
from tadu.linked_task import LinkedTask
from tadu.relinked_source import relinked_source
from tadu.source_link_error import SourceLinkError

ENTRY = LINK.tasks[0]
MOVE = LinkMove(Path(), (LINK,), ENTRY.repository, "elsewhere", {ENTRY.task: "t-new"})


def test_a_newer_revision_and_a_link_already_moved_are_taken() -> None:
    newer = replace(LINK, revision="newer")
    assert current_source_link((newer,), LINK, MOVE) is newer
    moved = relinked_source(LINK, MOVE)
    assert moved != LINK
    assert current_source_link((moved,), LINK, MOVE) is moved


@pytest.mark.parametrize(
    "links",
    [
        (),
        (replace(LINK, source="mail:other"),),
        (replace(LINK, released="2026-12-27"),),
        (replace(LINK, tasks=(LinkedTask("other", ENTRY.task, ENTRY.mark),)),),
    ],
    ids=["gone", "another source", "released", "other tasks"],
)
def test_a_link_that_says_something_else_is_refused(links: tuple[object, ...]) -> None:
    with pytest.raises(SourceLinkError, match="was changed or removed while the task moved"):
        current_source_link(links, LINK, MOVE)  # type: ignore[arg-type]
