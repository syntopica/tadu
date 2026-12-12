"""What the machine checks found about one source."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceCheck:
    """`quote` is found, found-on-page, unchecked or missing; `problem_code` is a doctor code."""

    hash: str | None
    quote: str
    reason: str
    problem_code: str | None
    message: str
