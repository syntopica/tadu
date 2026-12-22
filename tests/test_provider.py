from dataclasses import FrozenInstanceError

import pytest

from tadu.provider import Provider


def test_a_provider_cannot_be_changed() -> None:
    provider = Provider("mail", ("/bin/x",), ())
    with pytest.raises(FrozenInstanceError):
        provider.name = "other"  # type: ignore[misc]
