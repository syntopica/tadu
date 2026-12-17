"""Index every record of a checkout for a command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_record_index import build_record_index
from tadu.repository_fact_index import repository_fact_index

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.record_index import RecordIndex


def repository_record_index(top: Path) -> RecordIndex:
    """The facts, findings and checks under `top`, with a warning for each manifest skipped."""
    return build_record_index(repository_fact_index(top))
