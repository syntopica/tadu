import json
from pathlib import Path

from fact_context import fact_context
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_fmt_text import fact_fmt_text


def test_shuffled_keys_are_rewritten_canonically(tmp_path: Path) -> None:
    item = sealed_fact(A)
    collection, _, _ = fact_context(tmp_path, [])
    shuffled = json.dumps(dict(reversed(list(item.items()))))
    assert fact_fmt_text(collection, item, shuffled) == canonical_fact_text(item)


def test_canonical_text_is_left_alone(tmp_path: Path) -> None:
    item = sealed_fact(A)
    collection, _, _ = fact_context(tmp_path, [])
    assert fact_fmt_text(collection, item, canonical_fact_text(item)) is None


def test_a_rewrite_that_would_drop_a_value_is_refused(tmp_path: Path) -> None:
    item = sealed_fact(A, notes=[])
    collection, _, _ = fact_context(tmp_path, [])
    assert fact_fmt_text(collection, item, json.dumps(item)) is None


def test_newer_and_invalid_facts_are_left_alone(tmp_path: Path) -> None:
    collection, _, _ = fact_context(tmp_path, [])
    assert fact_fmt_text(collection, sealed_fact(A, tadu=3), "{}") is None
    assert fact_fmt_text(collection, sealed_fact(A, title=""), "{}") is None
