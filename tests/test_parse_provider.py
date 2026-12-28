from pathlib import Path

import pytest
from absolute_program import absolute_program

from tadu.config_error import ConfigError
from tadu.parse_provider import parse_provider
from tadu.provider import Provider

FILE = Path("config.toml")


def test_a_provider_without_auto() -> None:
    program = absolute_program("x")
    provider = parse_provider("mail", {"command": [program, "y"]}, FILE)
    assert provider == Provider("mail", (program, "y"), ())


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("mail", 3),
        ("Mail", {"command": ["/a"]}),
        ("a:b", {"command": ["/a"]}),
        ("mail", {}),
        ("mail", {"command": ["/a", 1]}),
        ("mail", {"command": ["/a"], "auto": "/work"}),
        ("mail", {"command": ["/a"], "auto": [1]}),
    ],
)
def test_what_is_refused(name: str, value: object) -> None:
    with pytest.raises(ConfigError, match=r"config\.toml: providers\."):
        parse_provider(name, value, FILE)
