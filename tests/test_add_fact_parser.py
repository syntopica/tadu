import pytest

from tadu.build_parser import build_parser


def test_every_subcommand_parses() -> None:
    parser, commands = build_parser(None)
    assert "fact" in commands
    assert list(commands)[-4:] == ["fact", "finding", "check", "assessment"]
    args = parser.parse_args(["fact", "set", "f-1", "a=b", "c=d", "--write", "--dir", "x"])
    assert (args.fact_command, args.fact_id, args.changes) == ("set", "f-1", ["a=b", "c=d"])
    assert (args.write, args.dir) == (True, "x")
    args = parser.parse_args(["fact", "check", "--dir", "x", "f-1"])
    assert (args.fact_command, args.dir) == ("check", "x")
    assert parser.parse_args(["fact", "init"]).dir == "facts"
    args = parser.parse_args(["fact", "source", "f-1", "url", "--url", "u", "--quote", "q"])
    assert (args.source_kind, args.source_url, args.write) == ("url", "u", False)


def test_a_subcommand_is_required() -> None:
    parser, _ = build_parser(None)
    with pytest.raises(SystemExit) as stopped:
        parser.parse_args(["fact"])
    assert stopped.value.code == 2


def test_verify_refute_and_drop_parse() -> None:
    parser, _ = build_parser(None)
    args = parser.parse_args(["fact", "verify", "f-1", "--by", "owner", "--write"])
    assert (args.fact_command, args.fact_id, args.by, args.write) == (
        "verify",
        "f-1",
        "owner",
        True,
    )
    args = parser.parse_args(["fact", "refute", "f-1", "--resolution", "wrong"])
    assert (args.fact_command, args.resolution, args.dir) == ("refute", "wrong", "facts")
    assert parser.parse_args(["fact", "drop", "f-1", "--resolution", "r"]).write is False
    with pytest.raises(SystemExit):
        parser.parse_args(["fact", "drop", "f-1", "--by", "o", "--resolution", "r"])
    with pytest.raises(SystemExit):
        parser.parse_args(["fact", "verify", "f-1"])
