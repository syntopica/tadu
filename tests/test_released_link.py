from dataclasses import replace
from datetime import date

import pytest
from sample_link import LINK

from tadu.released_link import released_link
from tadu.source_link_error import SourceLinkError

TODAY = date(2025, 3, 4)


def test_the_active_link_is_released_with_its_tasks() -> None:
    old = replace(LINK, name="old.json", released="2025-01-02")
    assert released_link((old, LINK), "mail:a", TODAY) == replace(LINK, released="2025-03-04")


def test_no_active_link() -> None:
    with pytest.raises(SourceLinkError, match=r"^no active link for mail:b$"):
        released_link((LINK,), "mail:b", TODAY)
    old = replace(LINK, released="2025-01-02")
    last = replace(LINK, name="1.json", released="2025-02-03")
    with pytest.raises(SourceLinkError, match=r"no active link for mail:a: .* 2025-02-03"):
        released_link((last, old), "mail:a", TODAY)
