import pytest

from tadu.build_parser import build_parser

BASE = ["adopt", "mail:a", "--workspace", "w", "--repository", "shop"]


def test_adopt_takes_a_title_or_a_task() -> None:
    parser, commands = build_parser(None)
    assert "adopt" in commands
    args = parser.parse_args([*BASE, "--title", "Quote", "--label", "a", "--write", "--json"])
    assert (args.title, args.task, args.labels, args.no_id) == ("Quote", None, ["a"], False)
    assert (args.write, args.json) == (True, True)
    for extra in ([], ["--title", "a", "--task", "t-1"]):
        with pytest.raises(SystemExit):
            parser.parse_args([*BASE, *extra])


def test_release_takes_a_source() -> None:
    parser, commands = build_parser(None)
    assert "release" in commands
    args = parser.parse_args(["release", "mail:a", "--workspace", "w"])
    assert (args.source, args.workspace, args.write, args.json) == ("mail:a", "w", False, False)


def test_settle_takes_a_workspace() -> None:
    parser, commands = build_parser(None)
    assert "settle" in commands
    args = parser.parse_args(["settle", "--workspace", "w"])
    assert (args.workspace, args.write, args.json) == ("w", False, False)
