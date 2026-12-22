from dataclasses import replace

import pytest

from tadu.active_link import active_link
from tadu.source_link import SourceLink
from tadu.source_link_error import SourceLinkError

LINK = SourceLink("0b6f.json", "mail:a:b", "r1", (), None)
RELEASED = replace(LINK, name="9d.json", released="2026-12-22")


def test_the_one_link_of_a_source() -> None:
    assert active_link((RELEASED, LINK), LINK.source) == LINK
    assert active_link((LINK,), "mail:other") is None


def test_two_active_links_for_one_source() -> None:
    with pytest.raises(SourceLinkError, match=r"2 active links .*0b6f\.json, 1c7a\.json"):
        active_link((LINK, replace(LINK, name="1c7a.json")), LINK.source)


def test_a_released_link_is_not_active() -> None:
    assert active_link((RELEASED,), LINK.source) is None


def test_a_long_id_never_cuts_the_file_names_or_the_repair() -> None:
    source = "mail:" + "a" * 1000
    link = replace(LINK, source=source)
    with pytest.raises(SourceLinkError) as caught:
        active_link((link, replace(link, name="1c7a.json")), source)
    said = str(caught.value)
    assert "0b6f.json, 1c7a.json" in said
    assert "merge their `tasks` into one file, delete the others from source-links/, push" in said
    assert len(said) <= 1000
