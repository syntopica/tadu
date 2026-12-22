"""Give a program its standard input."""

from __future__ import annotations

from contextlib import suppress
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import IO


def feed_stream(stream: IO[bytes], data: bytes) -> None:
    """Write `data` to `stream` and close it; a program that stops reading is no error."""
    # OSError, not only BrokenPipeError: Windows reports a closed pipe as EINVAL
    with suppress(OSError), stream:
        stream.write(data)
