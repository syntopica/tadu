import pytest

from tadu.command_line_parser import command_line_parser
from tadu.parse_command_line import parse_command_line


def test_one_parser_serves_every_command_line() -> None:
    assert command_line_parser("x") is command_line_parser("x")
    assert command_line_parser("x")[0].description == "x"


def test_a_command_line_leaves_nothing_for_the_next(tmp_path: object) -> None:
    plain = ["list", "--no-config", str(tmp_path)]
    first = vars(parse_command_line(plain, {}))
    given = [*plain, "--limit", "3", "--category", "cli", "--json"]
    assert vars(parse_command_line(given, {}))["limit"] == 3
    for refused in (["list", "--limit", "x"], ["show"], ["list", "--help"], ["nope"]):
        with pytest.raises(SystemExit):
            parse_command_line(refused, {})
    assert vars(parse_command_line(plain, {})) == first
