import argparse

import pytest

from tadu.add_fact_add_arguments import add_fact_add_arguments

REQUIRED = [
    *("--topic", "t", "--subject", "s", "--predicate", "p", "--value", "v", "--title", "T"),
    *("--as-of", "2026-01-01", "--statement", "a", "--statement", "b", "--by", "owner"),
]


def parse(*words: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser(exit_on_error=False)
    add_fact_add_arguments(parser)
    return parser.parse_args([*REQUIRED, *words])


def test_required_and_optional() -> None:
    args = parse("--source-kind", "url", "--url", "u", "--supersedes", "f-1")
    assert (args.statement, args.by, args.source_kind) == (["a", "b"], "owner", "url")
    assert (args.supersedes, args.source_url) == ("f-1", "u")
    assert parse().source_kind is None


def test_as_is_the_actor_flag_too() -> None:
    parser = argparse.ArgumentParser()
    add_fact_add_arguments(parser)
    assert parser.parse_args([*REQUIRED[:-2], "--as", "agent:x"]).by == "agent:x"


def test_the_actor_is_required() -> None:
    parser = argparse.ArgumentParser(exit_on_error=False)
    add_fact_add_arguments(parser)
    with pytest.raises(argparse.ArgumentError, match="--by"):
        parser.parse_args(REQUIRED[:-2])
