"""The error of a program that gave no usable answer."""

from __future__ import annotations


class ProgramError(ValueError):
    """It could not start, ran out of time or, when `flooded`, wrote too much."""

    def __init__(self, message: str, *, flooded: bool = False) -> None:
        super().__init__(message)
        self.flooded = flooded
