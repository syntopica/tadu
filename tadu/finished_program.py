"""What a program left behind once it exited."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FinishedProgram:
    """Its exit status and everything it wrote to standard output and standard error."""

    code: int
    out: bytes
    err: bytes
