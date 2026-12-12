from datetime import datetime, tzinfo
from typing import override

from golden_now import NOW


class FixedDatetime(datetime):
    @classmethod
    @override
    def now(cls, tz: tzinfo | None = None) -> "FixedDatetime":
        return cls.fromtimestamp(NOW.timestamp(), tz)
