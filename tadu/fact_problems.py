"""Check one fact file's record against its collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_content_problems import fact_content_problems
from tadu.fact_list_problems import fact_list_problems
from tadu.fact_reference_problems import fact_reference_problems
from tadu.fact_required_keys import FACT_REQUIRED_KEYS
from tadu.fact_sources_problems import fact_sources_problems
from tadu.fact_state_problems import fact_state_problems
from tadu.fact_text_problems import fact_text_problems

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def fact_problems(fact: dict[str, object], collection: FactCollection) -> tuple[str, ...]:
    """Every problem one file can show, each starting with its key path. The seal is not recomputed."""
    return (
        *(f"{k}: required" for k in FACT_REQUIRED_KEYS if k not in fact),
        *fact_reference_problems(fact),
        *fact_content_problems(fact, collection),
        *fact_text_problems(fact),
        *fact_list_problems(fact),
        *fact_state_problems(fact),
        *fact_sources_problems(fact),
    )
