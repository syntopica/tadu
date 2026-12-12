from pathlib import Path

from tadu.fact_collection import FactCollection
from tadu.load_fact_collection import load_fact_collection


def fact_collection_at(root: Path) -> FactCollection:
    return load_fact_collection(root / "facts" / "tadu-facts.json")
