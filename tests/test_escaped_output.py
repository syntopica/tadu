"""No command passes a control character of a record on to the terminal."""

import json
import sys
from pathlib import Path

import pytest
from attention_repo import attention_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.with_escaped_output import with_escaped_output

ATTACK = "Pay\x1b]0;owned\x07 \x9b31mnow"
SHOWN = "Pay\\u001b]0;owned\\u0007 \\u009b31mnow"


@pytest.mark.parametrize("command", ["list", "ready", "next", "urgent", "prime", "show"])
@pytest.mark.parametrize("format2", [True, False])
def test_a_title_is_shown_escaped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: str, *, format2: bool
) -> None:
    if format2:
        root = task_backlog(tmp_path, [sample_task(1, priority="urgent") | {"title": ATTACK}])
        key = sample_id(1)
    else:
        root = attention_repo(tmp_path, f"- [ ] {ATTACK}\n\n  Priority: urgent\n")
        assert main(["list", str(root), "--json"]) == 0
        key = json.loads(capsys.readouterr().out)["key"]
    argv = ["show", key, str(root)] if command == "show" else [command, str(root)]
    main(argv)
    out, err = capsys.readouterr()
    assert SHOWN in out
    assert not [c for c in out + err if ord(c) < 32 and c not in "\n\t"]


@pytest.mark.skipif(sys.platform == "win32", reason="no such name on Windows")
def test_a_message_printed_before_the_command_runs_is_escaped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    newer = task_backlog(tmp_path / "newer\x1b[31m", [], {"tadu": 3, "categories": {}})
    config = tmp_path / "config\x1b[31m.toml"
    config.write_text("no toml")
    for argv in (
        ["list", str(newer)],
        ["fmt", str(newer), str(tmp_path / "other"), "--repository", "none"],
        ["list", "--config", str(config)],
    ):
        assert main(argv) == 2
        err = capsys.readouterr().err
        assert "\\u001b[31m" in err
        assert "\x1b" not in err


def test_an_escaped_stream_is_otherwise_the_stream_it_wraps(
    capsys: pytest.CaptureFixture[str],
) -> None:
    def run() -> int:
        assert sys.stdout.encoding == encoding
        sys.stdout.flush()
        sys.stdout.write("\x07\n")
        return 0

    encoding = sys.stdout.encoding
    assert with_escaped_output(run) == 0
    assert capsys.readouterr().out == "\\u0007\n"


def test_the_streams_are_the_callers_again_afterwards(tmp_path: Path) -> None:
    before = sys.stdout, sys.stderr
    main(["list", str(tmp_path / "none")])
    assert (sys.stdout, sys.stderr) == before
