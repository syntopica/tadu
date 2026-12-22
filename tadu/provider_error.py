"""The error of a provider, or of a source named for one."""

from __future__ import annotations


class ProviderError(ValueError):
    """`silent`: the program could not start or ran out of time, so asking again is no use."""

    def __init__(self, message: str, *, silent: bool = False) -> None:
        super().__init__(message)
        self.silent = silent
