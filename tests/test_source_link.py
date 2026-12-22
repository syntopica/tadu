import dataclasses

import pytest

from tadu.source_link import SourceLink


def test_a_link_is_frozen() -> None:
    link = SourceLink("0b6f.json", "mail:a", "r1", (), None)
    with pytest.raises(dataclasses.FrozenInstanceError):
        link.released = "2026-12-22"  # type: ignore[misc]
