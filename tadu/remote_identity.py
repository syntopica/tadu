"""What makes two remote addresses the same remote."""

from __future__ import annotations

from urllib.parse import urlsplit

from tadu.forge_remote_parts import forge_remote_parts

DEFAULT_PORTS = {"https": 443, "ssh": 22, "git": 9418, "git+ssh": 22}


def remote_identity(url: str) -> tuple[str, str, int | None] | str:
    """(host, path, port not the scheme's own), or the text when the address has no such parts."""
    text = url.strip()
    try:
        parts = forge_remote_parts(text)
        if parts is None:
            return text
        split = urlsplit(text) if "://" in text else None
        port = split.port if split else None
    except ValueError:
        return text
    if split and port == DEFAULT_PORTS.get(split.scheme.lower()):
        port = None
    return *parts, port
