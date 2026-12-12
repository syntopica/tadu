from pathlib import Path

import pytest

from tadu.fact_collection_error import FactCollectionError
from tadu.read_fact_manifest import read_fact_manifest


def test_object_is_returned(tmp_path: Path) -> None:
    path = tmp_path / "m.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    assert read_fact_manifest(path) == {"a": 1}


def test_non_object_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "m.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(FactCollectionError, match="JSON object"):
        read_fact_manifest(path)
