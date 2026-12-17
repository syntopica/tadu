"""Declare the options of `list` and `show` that findings and checks share."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse


def add_record_reading_arguments(
    name: str, listing: argparse.ArgumentParser, show: argparse.ArgumentParser
) -> None:
    """The scope, the filters and the id."""
    listing.add_argument(
        "--dir", default=".", help="a collection, or a directory of the checkout for all of them"
    )
    for key in ("topic", "subject", "person"):
        listing.add_argument(f"--{key}", help=f"only this {key}")
    listing.add_argument("--json", action="store_true", help="print the records as JSON")
    show.add_argument("--dir", default=".", help="any directory of the checkout (default: .)")
    show.add_argument("record_id", metavar="ID", help=f"a {name} id or a unique prefix")
