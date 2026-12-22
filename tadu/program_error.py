"""The error of a program that gave no usable answer."""

from __future__ import annotations


class ProgramError(ValueError):
    """It could not start, ran out of time or wrote too much."""
