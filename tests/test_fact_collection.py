from pathlib import Path

from tadu.fact_collection import FactCollection


def test_collection_holds_its_settings() -> None:
    path = Path("facts/tadu-facts.json")
    collection = FactCollection(path.parent, path, 2, "n", {}, {}, 14, {}, (), ())
    assert (collection.directory, collection.claimed_stale_after_days) == (path.parent, 14)
