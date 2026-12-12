"""The error for an evidence path that cannot be used."""

from __future__ import annotations


class EvidenceError(Exception):
    """An evidence path problem; `code` is the doctor code, V009 or V020."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
