"""Write a link as the text of its file."""

from __future__ import annotations

import dataclasses
import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.source_link import SourceLink


def source_link_text(link: SourceLink) -> str:
    """Version 1 JSON, two-space indent, ending in a newline; `released` only when set."""
    data: dict[str, object] = {"version": 1, "source": link.source, "revision": link.revision}
    data["tasks"] = [dataclasses.asdict(task) for task in link.tasks]
    if link.released is not None:
        data["released"] = link.released
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
