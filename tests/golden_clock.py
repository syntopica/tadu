import itertools
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, tzinfo
from typing import override

import pytest

NOW = datetime(2026, 11, 15, 12, 0, tzinfo=UTC)


class FixedDatetime(datetime):
    @classmethod
    @override
    def now(cls, tz: tzinfo | None = None) -> "FixedDatetime":
        return cls.fromtimestamp(NOW.timestamp(), tz)


@contextmanager
def golden_clock() -> Iterator[None]:
    """The clock stopped at 2026-11-15 12:00 UTC, and uuid4 a counter from 1."""
    counter = itertools.count(1)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("tadu.dispatch.datetime", FixedDatetime)
        patch.setattr("tadu.board_payload.datetime", FixedDatetime)
        patch.setattr(uuid, "uuid4", lambda: uuid.UUID(int=next(counter), version=4))
        yield
