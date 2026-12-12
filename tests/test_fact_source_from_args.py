import argparse
from pathlib import Path

import pytest
from sample_fact_tree import tree

from tadu.fact_source_from_args import fact_source_from_args
from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS
from tadu.fact_usage_error import FactUsageError


def args(**given: object) -> argparse.Namespace:
    return argparse.Namespace(**{f"source_{f}": given.get(f) for f in FACT_SOURCE_OPTION_FIELDS})


def test_no_kind_no_options(tmp_path: Path) -> None:
    assert fact_source_from_args(args(), None, tree(tmp_path, [])) is None


def test_options_without_a_kind(tmp_path: Path) -> None:
    with pytest.raises(FactUsageError, match="--quote not valid for no source: give --source-kind"):
        fact_source_from_args(args(quote="q"), None, tree(tmp_path, []))


def test_an_option_the_kind_does_not_take(tmp_path: Path) -> None:
    with pytest.raises(FactUsageError, match="--path, --attested-by not valid for a url source"):
        fact_source_from_args(args(path="p", by="x", url="u"), "url", tree(tmp_path, []))


def test_a_document_gets_its_hash_after_the_path(tmp_path: Path) -> None:
    (tmp_path / "p.txt").write_text("hello")
    source = fact_source_from_args(
        args(root=None, path="p.txt", page=2, quote="hello"), "document", tree(tmp_path, [])
    )
    assert source is not None
    assert list(source) == ["kind", "path", "sha256", "page", "quote"]
    assert source["page"] == 2


def test_a_kind_without_a_file_has_no_hash(tmp_path: Path) -> None:
    source = fact_source_from_args(
        args(by="owner", date="2026-01-01", quote="said so"), "attestation", tree(tmp_path, [])
    )
    assert source == {
        "kind": "attestation",
        "by": "owner",
        "date": "2026-01-01",
        "quote": "said so",
    }
