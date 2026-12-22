from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.adoptable_item import adoptable_item
from tadu.provider import Provider
from tadu.provider_error import ProviderError


@pytest.mark.parametrize("state", ["open", "completed", "missing", "unknown"])
def test_only_an_open_item(tmp_path: Path, state: str) -> None:
    command = fake_provider(tmp_path, {"a": {"state": state, "revision": "r1", "title": "Quote"}})
    provider = Provider("mail", tuple(command), ())
    if state == "open":
        assert adoptable_item(provider, "a").title == "Quote"
        return
    with pytest.raises(ProviderError, match=state):
        adoptable_item(provider, "a")
