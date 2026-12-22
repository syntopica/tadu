"""Gather what a program writes to one of its pipes."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from io import BufferedReader


def collect_stream(
    stream: BufferedReader, into: bytearray, limit: int, stop: Callable[[], None]
) -> None:
    """Add what arrives on `stream` to `into`; past `limit` bytes call `stop` and read no more.

    Closes the stream itself: closing it from another thread would wait for the read to end.
    """
    with stream:
        while chunk := stream.read1(65_536):
            into.extend(chunk)
            if len(into) > limit:
                stop()
                return
