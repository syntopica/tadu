from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest

from tadu.settle_status import SettleStatus


def test_a_status_cannot_change() -> None:
    status = SettleStatus(datetime(2026, 12, 22, tzinfo=UTC), "ran", 4, 2)
    with pytest.raises(FrozenInstanceError):
        status.person = 0  # type: ignore[misc]
