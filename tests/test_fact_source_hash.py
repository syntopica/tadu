import hashlib
from pathlib import Path

import pytest
from needs_permission_bits import needs_permission_bits
from sample_fact_tree import tree

from tadu.fact_source_hash import fact_source_hash
from tadu.fact_write_error import FactWriteError


def test_hash_of_the_file(tmp_path: Path) -> None:
    (tmp_path / "p.txt").write_bytes(b"abc")
    source: dict[str, object] = {"kind": "document", "path": "p.txt"}
    assert fact_source_hash(tree(tmp_path, []), source) == hashlib.sha256(b"abc").hexdigest()


def test_missing_and_escaping_paths(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    with pytest.raises(FactWriteError, match=r"path: .*missing"):
        fact_source_hash(collection, {"kind": "document", "path": "none.txt"})
    with pytest.raises(FactWriteError, match=r"escapes"):
        fact_source_hash(collection, {"kind": "document", "path": "../x"})


@needs_permission_bits
def test_unreadable_file(tmp_path: Path) -> None:
    (tmp_path / "p.txt").write_bytes(b"abc")
    (tmp_path / "p.txt").chmod(0)
    try:
        with pytest.raises(FactWriteError, match="path:"):
            fact_source_hash(tree(tmp_path, []), {"kind": "document", "path": "p.txt"})
    finally:
        (tmp_path / "p.txt").chmod(0o644)
