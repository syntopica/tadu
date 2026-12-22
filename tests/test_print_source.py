import json

import pytest

from tadu.print_source import print_source
from tadu.provider_item import ProviderItem

PARTS = tuple(f"part\x1b {number}" for number in range(23))
ITEM = ProviderItem("a", "open", "r1", "Quote\x07\nnow", PARTS)


def test_text(capsys: pytest.CaptureFixture[str]) -> None:
    print_source("mail:a", ITEM, {"written": False}, as_json=False)
    lines = capsys.readouterr().out.splitlines()
    assert lines[:2] == ["mail:a (open): Quote now", "  - part 0"]
    assert lines[-2:] == ["  (3 more parts left out)", "written: False"]
    assert len(lines) == 23


def test_json(capsys: pytest.CaptureFixture[str]) -> None:
    print_source("mail:a", ITEM, {"written": True}, as_json=True)
    value = json.loads(capsys.readouterr().out)
    assert (value["title"], value["parts_left_out"], value["written"]) == ("Quote now", 3, True)
    assert (value["source"], value["state"], len(value["parts"])) == ("mail:a", "open", 20)


def test_no_title_and_no_parts(capsys: pytest.CaptureFixture[str]) -> None:
    print_source("mail:a", ProviderItem("a", "open", "r1", None, ()), {}, as_json=False)
    assert capsys.readouterr().out == "mail:a (open): \n"
