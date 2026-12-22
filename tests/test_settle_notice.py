from datetime import UTC, datetime, timedelta

import pytest

from tadu.settle_notice import settle_notice
from tadu.settle_status import SettleStatus

NOW = datetime(2026, 12, 22, 12, tzinfo=UTC)
OLD = NOW - timedelta(hours=25)


@pytest.mark.parametrize(
    ("status", "said"),
    [
        (None, "settle has never run on this machine"),
        (SettleStatus(NOW, "failed", 0, 0), "the last settle failed"),
        (SettleStatus(OLD, "failed", 4, 2), "the last settle failed"),
        (SettleStatus(OLD, "ran", 4, 0), "settle last ran more than a day ago"),
        (SettleStatus(OLD, "ran", 4, 2), "settle last ran more than a day ago"),
        (SettleStatus(NOW - timedelta(hours=24), "ran", 4, 0), None),
        (SettleStatus(NOW, "ran", 4, 1), "1 source link needs a person"),
        (SettleStatus(NOW, "ran", 4, 2), "2 source links need a person"),
        (SettleStatus(NOW, "ran", 4, 0), None),
        (
            SettleStatus(NOW + timedelta(hours=2), "ran", 4, 0),
            "settle last ran more than a day ago",
        ),
    ],
)
def test_the_line(status: SettleStatus | None, said: str | None) -> None:
    assert settle_notice(status, NOW) == said
