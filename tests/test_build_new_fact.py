import argparse
from datetime import date
from pathlib import Path

import pytest
from sample_fact_tree import tree

from tadu.build_new_fact import build_new_fact
from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS
from tadu.fact_write_error import FactWriteError
from tadu.is_fact_id import is_fact_id


def args(**change: object) -> argparse.Namespace:
    base: dict[str, object] = {
        "title": "T",
        "topic": "housing",
        "subject": "home",
        "predicate": "letter-received",
        "value": "2026-03-14",
        "as_of": "2026-03-14",
        "statement": ["S"],
        "by": "owner",
        "supersedes": None,
        "source_kind": None,
        **{f"source_{f}": None for f in FACT_SOURCE_OPTION_FIELDS},
    }
    return argparse.Namespace(**{**base, **change})


def test_a_claimed_fact(tmp_path: Path) -> None:
    fact = build_new_fact(args(), tree(tmp_path, []), date(2026, 12, 12))
    assert is_fact_id(str(fact.pop("id")))
    assert fact == {
        "tadu": 2,
        "record": "fact",
        "title": "T",
        "state": "claimed",
        "topic": "housing",
        "subject": "home",
        "predicate": "letter-received",
        "value": "2026-03-14",
        "as_of": "2026-03-14",
        "statement": ["S"],
        "created": "2026-12-12",
        "created_by": "owner",
    }


def test_source_and_supersedes(tmp_path: Path) -> None:
    given = args(source_kind="url", source_url="u", source_quote="q", supersedes="f-1")
    fact = build_new_fact(given, tree(tmp_path, []), date(2026, 12, 12))
    assert fact["sources"] == [{"kind": "url", "url": "u", "quote": "q"}]
    assert fact["supersedes"] == "f-1"


def test_a_value_of_the_wrong_type(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError, match="value:"):
        build_new_fact(args(value="soon"), tree(tmp_path, []), date(2026, 12, 12))
