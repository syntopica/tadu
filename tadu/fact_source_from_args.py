"""Build the source a command line describes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_option_flag import fact_option_flag
from tadu.fact_source_hash import fact_source_hash
from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS
from tadu.fact_source_options import FACT_SOURCE_OPTIONS
from tadu.fact_usage_error import FactUsageError

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def fact_source_from_args(
    args: argparse.Namespace, kind: str | None, collection: FactCollection
) -> dict[str, object] | None:
    """The source of `kind` from the `source_*` options; None for no kind and no options.

    A file's `sha256` is computed, not typed. FactUsageError for an option the kind does not
    take, or for options without a kind.
    """
    # keys: one entry per distinct field name
    given = {
        f: v for f in FACT_SOURCE_OPTION_FIELDS if (v := getattr(args, f"source_{f}")) is not None
    }
    allowed = FACT_SOURCE_OPTIONS[kind] if kind else ()
    stray = [fact_option_flag(f) for f in given if f not in allowed]
    if stray:
        what = f"a {kind} source" if kind else "no source: give --source-kind"
        msg = f"{', '.join(stray)} not valid for {what}"
        raise FactUsageError(msg)
    if kind is None:
        return None
    source: dict[str, object] = {"kind": kind}
    for field in allowed:
        if field in given:
            # keys: each field of the kind once
            source[field] = given[field]
        if field == "path" and field in given:
            source["sha256"] = fact_source_hash(collection, source)
    return source
