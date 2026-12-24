"""A text stream that passes on no control character and none its encoding cannot hold."""

from __future__ import annotations

from typing import TextIO

from tadu.escape_controls import escape_controls
from tadu.escape_unencodable import escape_unencodable


class EscapedStream:
    """Writes escaped text to `stream`; everything else is the stream's own."""

    def __init__(self, stream: TextIO) -> None:
        """Wrap `stream`, which stays open and usable by itself."""
        self._stream = stream

    def write(self, text: str) -> int:
        """Write the text, escaped where needed; the length of `text`, as streams do."""
        self._stream.write(escape_unencodable(escape_controls(text), self._stream.encoding))
        return len(text)

    def __getattr__(self, name: str) -> object:
        """`flush`, `fileno`, `encoding` and the rest."""
        return getattr(self._stream, name)
