"""The error for a fact change the format refuses."""

from __future__ import annotations


class FactWriteError(Exception):
    """A change that would break the format; `problems` name each key, and the command exits 1."""

    def __init__(self, problems: tuple[str, ...]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems
