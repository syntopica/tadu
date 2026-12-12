import argparse

from tadu.add_fact_source_arguments import add_fact_source_arguments
from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS


def test_unset_unless_given() -> None:
    parser = argparse.ArgumentParser()
    add_fact_source_arguments(parser)
    none = vars(parser.parse_args([]))
    assert set(none) == {f"source_{f}" for f in FACT_SOURCE_OPTION_FIELDS}
    assert set(none.values()) == {None}
    given = parser.parse_args(["--page", "3", "--version-date", "2026-01-01", "--attested-by", "x"])
    assert (given.source_page, given.source_version_date, given.source_by) == (3, "2026-01-01", "x")
