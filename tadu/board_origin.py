"""The origin of the board's own page."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from email.message import Message


def board_origin(headers: Message, *, secure: bool) -> str:
    """Scheme, host and port a browser puts in `Origin` for the board's page.

    The host is the request's own Host, so the caller checks that one first.
    """
    return f"{'https' if secure else 'http'}://{headers.get('Host')}"
