import itertools
import uuid
from collections.abc import Iterator
from contextlib import contextmanager

import pytest
from golden_fixed_datetime import FixedDatetime

# Every module on a command's path that reads the clock.
CLOCKS = (
    "board_handler",
    "board_payload",
    "board_preflight",
    "check_task_backlog",
    "codex_prompt_context",
    "dispatch",
    "legacy_closing_fields",
    "local_today",
    "loose_text_task",
    "signed_in_cards",
    "team_route",
)


@contextmanager
def golden_clock() -> Iterator[None]:
    """The clock stopped at 2026-11-15 12:00 UTC, and uuid4 a counter from 1."""
    counter = itertools.count(1)
    with pytest.MonkeyPatch.context() as patch:
        for module in CLOCKS:
            patch.setattr(f"tadu.{module}.datetime", FixedDatetime)
        patch.setattr(uuid, "uuid4", lambda: uuid.UUID(int=next(counter), version=4))
        yield
