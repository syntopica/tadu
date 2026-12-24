import pytest

from tadu.source_link_data import source_link_data
from tadu.source_link_error import SourceLinkError


def test_the_values_are_left_as_they_are() -> None:
    text = '{"version": 1, "source": 2, "revision": 3, "tasks": 4, "released": 5}'
    assert source_link_data(text)["tasks"] == 4


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "not strict JSON"),
        ('{"version": 1.0}', "not strict JSON"),
        ('{"a": "\\udcff"}', "UTF-8"),
        ("[" * 201 + "]" * 201, "nested deeper than 200 levels"),
        ("[]", "keys"),
        ('{"version": 2, "source": 2, "revision": 3, "tasks": 4}', "version"),
    ],
)
def test_what_is_no_link(text: str, reason: str) -> None:
    with pytest.raises(SourceLinkError, match=reason):
        source_link_data(text)
