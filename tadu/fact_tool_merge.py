"""Combine the runs of a fact tool over the checkouts of a scope."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_tool_result import fact_tool_result

if TYPE_CHECKING:
    from pathlib import Path


def fact_tool_merge(name: str, tops: list[Path], runs: list[tuple[int, str]]) -> dict[str, object]:
    """`fact_list`: every output joined. `fact_show`: the one run that succeeded.

    No run or several that succeeded is an error naming what each checkout said.
    """
    if name == "fact_list":
        return fact_tool_result(max(c for c, _ in runs), "\n".join(t for _, t in runs if t))
    found = [text for code, text in runs if code == 0]
    if len(found) == 1:
        return fact_tool_result(0, found[0])
    lines = [f"{top}: {text}" for top, (_, text) in zip(tops, runs, strict=True)]
    prefix = "ambiguous: several checkouts hold it\n" if found else ""
    return fact_tool_result(2, prefix + "\n".join(lines))
