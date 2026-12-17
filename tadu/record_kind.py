"""What tells one kind of collection record from another."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RecordKind:
    """The name, folder and id prefix of a kind, and how each of its keys is checked and written."""

    name: str
    folder: str
    prefix: str
    keys: tuple[str, ...]
    required: tuple[str, ...]
    lists: tuple[str, ...]
    filled: tuple[str, ...]
    lines: tuple[str, ...]
    dates: tuple[str, ...]
    choices: dict[str, tuple[str, ...]]
    managed: tuple[str, ...]
