from email.message import Message

import pytest

from tadu.board_origin import board_origin


@pytest.mark.parametrize(
    ("secure", "origin"),
    [(True, "https://board.example.com:8443"), (False, "http://board.example.com:8443")],
)
def test_the_scheme_and_port_are_part_of_it(origin: str, *, secure: bool) -> None:
    headers = Message()
    headers["Host"] = "board.example.com:8443"
    assert board_origin(headers, secure=secure) == origin
