from pathlib import Path

from tadu.fact_collection_error import FactCollectionError


def test_error_keeps_the_path_and_problems() -> None:
    error = FactCollectionError(Path("m.json"), ("tadu: missing",))
    assert (error.path, error.problems) == (Path("m.json"), ("tadu: missing",))
    assert str(error) == "m.json: tadu: missing"
