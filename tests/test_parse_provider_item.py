import pytest

from tadu.parse_provider_item import parse_provider_item
from tadu.provider_error import ProviderError
from tadu.provider_item import ProviderItem


def test_everything_an_item_can_hold() -> None:
    value = {
        "id": "a",
        "state": "open",
        "revision": "r" * 200,
        "title": "T",
        "parts": ["x"],
        "n": 1,
    }
    assert parse_provider_item("mail", value) == ProviderItem("a", "open", "r" * 200, "T", ("x",))


@pytest.mark.parametrize("state", ["missing", "unknown"])
@pytest.mark.parametrize("extra", [{}, {"revision": None, "title": None}])
def test_no_revision_is_needed_for_an_item_that_is_not_there(
    state: str, extra: dict[str, object]
) -> None:
    item = parse_provider_item("mail", {"id": "a", "state": state, **extra})
    assert item == ProviderItem("a", state, None, None, ())


@pytest.mark.parametrize(
    "value",
    [
        None,
        {"state": "open", "revision": "r"},
        {"id": 1, "state": "open", "revision": "r"},
        {"id": "a", "state": [], "revision": "r"},
        {"id": "a", "state": "closed", "revision": "r"},
        {"id": "a", "state": "open"},
        {"id": "a", "state": "completed", "revision": ""},
        {"id": "a", "state": "open", "revision": "r" * 201},
        {"id": "a", "state": "missing", "revision": 1},
        {"id": "a", "state": "open", "revision": "r", "title": 3},
        {"id": "a", "state": "open", "revision": "r", "parts": None},
        {"id": "a", "state": "open", "revision": "r", "parts": "x"},
        {"id": "a", "state": "open", "revision": "r", "parts": ["x", None]},
    ],
)
def test_an_item_that_does_not_fit(value: object) -> None:
    with pytest.raises(ProviderError, match="provider mail: "):
        parse_provider_item("mail", value)
