"""A text stream that never passes a control character on."""

from __future__ import annotations

from typing import TextIO

from tadu.escape_controls import escape_controls


class EscapedStream:
    """Writes escaped text to `stream`; everything else is the stream's own."""

    def __init__(self, stream: TextIO) -> None:
        """Wrap `stream`, which stays open and usable by itself."""
        self._stream = stream

    def write(self, text: str) -> int:
        """Write the text, its control characters escaped; the length of `text`, as streams do."""
        self._stream.write(escape_controls(text))
        return len(text)

    def __getattr__(self, name: str) -> object:
        """`flush`, `fileno`, `encoding` and the rest."""
        return getattr(self._stream, name)
