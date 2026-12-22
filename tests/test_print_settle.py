import json

import pytest
from sample_link import LINK

from tadu.print_settle import print_settle
from tadu.settle_row import SettleRow

NASTY = 'a\x1b]0;x\x07\udcff\n"b' + "y" * 2000


def test_one_json_object_for_each_link(capsys: pytest.CaptureFixture[str]) -> None:
    rows = [
        ("mail:a", LINK.tasks, SettleRow("settled", person=False, detail="")),
        (f"mail:{NASTY}", (), SettleRow("refused", person=True, detail=NASTY)),
    ]
    print_settle(rows, as_json=True)
    out = capsys.readouterr().out
    out.encode()
    first, second = [json.loads(line) for line in out.splitlines()]
    assert first == {
        "source": "mail:a",
        "code": "settled",
        "person": False,
        "detail": "",
        "tasks": [f"shop {LINK.tasks[0].task}"],
    }
    assert second["source"] == f"mail:{NASTY}"
    assert out.isascii()
    assert "\x1b" not in out
    assert "\x1b" not in second["detail"]
    assert len(second["detail"]) <= 1000


def test_lines_leave_the_silent_rows_out(capsys: pytest.CaptureFixture[str]) -> None:
    silent = [
        ("mail:a", LINK.tasks, SettleRow(code, person=False, detail=""))
        for code in ("settled", "waiting")
    ]
    done = ("mail:b", (), SettleRow("completed", person=False, detail=""))
    print_settle(
        [*silent, done, ("mail:c", LINK.tasks, SettleRow("held", person=True, detail=NASTY))],
        as_json=False,
    )
    out = capsys.readouterr().out
    out.encode()
    assert "mail:a" not in out
    assert "\x1b" not in out
    lines = out.splitlines()
    assert lines[0] == "mail:b: completed"
    assert lines[1].startswith("mail:c: held: a]0;x")
    assert lines[2:] == [f"  - shop {LINK.tasks[0].task}"]
